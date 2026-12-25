import httpx
from app.schemas.results import ToolResult
from app.schemas.enums import ToolResultStatus

def check_app_health_url(url:str)->ToolResult:
    try:
        r=httpx.get(url,timeout=10)
        ok=200 <= r.status_code < 400
        return ToolResult(status=ToolResultStatus.SUCCESS if ok else ToolResultStatus.WARNING,operation='check_app_health_url',component='health',message=f'HTTP {r.status_code} from {url}',succeeded=[url] if ok else [],failed=[] if ok else [url],data={'status_code':r.status_code,'text_start':r.text[:500]})
    except Exception as e:
        return ToolResult(status=ToolResultStatus.FAILED,operation='check_app_health_url',component='health',message=str(e),failed=[url],next_safe_step='Verify URL, port, DNS, and pod/network status.')
