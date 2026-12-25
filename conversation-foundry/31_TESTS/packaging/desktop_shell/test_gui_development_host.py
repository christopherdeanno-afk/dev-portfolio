from __future__ import annotations
import importlib.util, json, shutil, sys, tempfile, threading, unittest
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen
ROOT=Path(__file__).resolve().parents[3]
DEV=ROOT/'20_DESKTOP_APPLICATION'/'runtime_shell'/'development_host'/'dev_host.py'
FRONT=ROOT/'20_DESKTOP_APPLICATION'/'runtime_shell'/'react_frontend'
TAURI=ROOT/'20_DESKTOP_APPLICATION'/'runtime_shell'/'tauri_native_shell'

def load_dev():
    spec=importlib.util.spec_from_file_location('conversation_foundry_dev_host_test',DEV); assert spec and spec.loader
    mod=importlib.util.module_from_spec(spec); sys.modules[spec.name]=mod; spec.loader.exec_module(mod); return mod

def req(url,method='GET',payload=None):
    data=None if payload is None else json.dumps(payload).encode(); r=Request(url,method=method,data=data)
    if data is not None:r.add_header('content-type','application/json')
    with urlopen(r,timeout=5) as f:return f.status,json.loads(f.read())

class GuiDevelopmentHostTests(unittest.TestCase):
    def test_dependency_free_typescript_slice_compiles(self):
        tsc=shutil.which('tsc')
        if not tsc:self.skipTest('tsc unavailable')
        m=load_dev()
        with tempfile.TemporaryDirectory() as tmp:
            out=m.compile_frontend(Path(tmp)/'compiled',tsc=tsc)
            for name in ('desktopApi.js','developmentDesktopApi.js','foundryApp.js','devBootstrap.js'):self.assertTrue((out/name).is_file(),name)
    def test_tauri_consumes_same_canonical_app(self):
        self.assertIn('../../react_frontend/src/foundryApp',(TAURI/'src'/'App.tsx').read_text())
        self.assertIn('FoundryDesktopAPI',(TAURI/'src'/'desktopBridge.ts').read_text())
        self.assertNotIn('@tauri-apps',(FRONT/'src'/'foundryApp.ts').read_text())
    def test_dev_host_engine_native_simulation_and_drop(self):
        m=load_dev()
        with tempfile.TemporaryDirectory() as tmp:
            b=Path(tmp); compiled=b/'compiled';compiled.mkdir();(compiled/'devBootstrap.js').write_text('x')
            react=b/'react.js';dom=b/'dom.js';react.write_text('x');dom.write_text('x')
            source=b/'fixture.md';source.write_text('alpha GUI searchable payload');library=b/'library'
            cfg=m.DevelopmentHostConfig(compiled,react,dom,(str(source),),str(library),str(b/'out.zip'),(str(source),));state=m.DevelopmentHostState();server=m.create_server(cfg,port=0,state=state)
            th=threading.Thread(target=server.serve_forever,kwargs={'poll_interval':.05},daemon=True);th.start();host,port=server.server_address[:2];base=f'http://{host}:{port}'
            try:
                _,p=req(base+'/__foundry_dev__/status');self.assertFalse(p['result']['production_tauri_replaced'])
                _,p=req(base+'/__foundry_dev__/native/open-files');self.assertEqual(p['result'],[str(source)])
                _,p=req(base+'/__foundry_dev__/engine','POST',{'operation':'vault.initialize','params':{'library':str(library)}});self.assertTrue(p['ok'])
                _,p=req(base+'/__foundry_dev__/engine','POST',{'operation':'asset.ingest_selected_file','params':{'library':str(library),'source':str(source),'managed_copy':True,'selection_origin':'desktop_test_harness'}});self.assertTrue(p['ok'])
                _,p=req(base+'/__foundry_dev__/engine','POST',{'operation':'asset.search','params':{'library':str(library),'query':'searchable'}});self.assertEqual(len(p['result']),1)
                _,p=req(base+'/__foundry_dev__/simulate-drop','POST');self.assertEqual(p['result']['paths'],[str(source)])
                _,p=req(base+'/__foundry_dev__/events?after=0');self.assertEqual(p['result']['events'][0]['type'],'drop')
                req(base+'/__foundry_dev__/native/reveal','POST',{'path':str(source)});req(base+'/__foundry_dev__/native/open-default','POST',{'path':str(source)})
                _,p=req(base+'/__foundry_dev__/actions');self.assertEqual([x['action'] for x in p['result']],['reveal','open-default'])
            finally:
                server.shutdown();server.server_close();th.join(5);self.assertFalse(th.is_alive())
    def test_loopback_only_and_allowlist(self):
        m=load_dev()
        with tempfile.TemporaryDirectory() as tmp:
            b=Path(tmp);c=b/'c';c.mkdir();r=b/'r.js';d=b/'d.js';r.write_text('x');d.write_text('x');cfg=m.DevelopmentHostConfig(c,r,d)
            with self.assertRaisesRegex(ValueError,'loopback-only'):m.create_server(cfg,host='0.0.0.0')
            server=m.create_server(cfg,port=0);th=threading.Thread(target=server.serve_forever,daemon=True);th.start();host,port=server.server_address[:2]
            try:
                with self.assertRaises(HTTPError) as caught:req(f'http://{host}:{port}/__foundry_dev__/engine','POST',{'operation':'python.eval','params':{}})
                self.assertEqual(json.loads(caught.exception.read())['error']['code'],'unsupported_operation')
            finally:server.shutdown();server.server_close();th.join(5)
if __name__=='__main__':unittest.main(verbosity=2)
