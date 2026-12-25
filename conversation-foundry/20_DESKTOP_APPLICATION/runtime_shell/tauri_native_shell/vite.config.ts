import { defineConfig, searchForWorkspaceRoot } from "vite";
import react from "@vitejs/plugin-react";
export default defineConfig({plugins:[react()],clearScreen:false,server:{port:1420,strictPort:true,fs:{allow:[searchForWorkspaceRoot(process.cwd()),"../react_frontend"]}},envPrefix:["VITE_","TAURI_"],build:{target:process.env.TAURI_ENV_PLATFORM==="windows"?"chrome105":"safari13"}});
