import json
from pathlib import Path
from .schemas import StructuredResult
def billing_products_configured():
    p=Path(__file__).resolve().parents[2]/"config/billing_products.json"
    return p.exists()
def verify_purchase(req):
    if not billing_products_configured():
        return StructuredResult(status="NOT_CONFIGURED", operation="verify purchase", component="billing",
          message="Billing products/config and Google Play server-side verification credentials are missing.",
          succeeded=["received verification request"], failed=["billing config missing"], not_attempted=["Google Play Developer API verification"],
          evidence_path="ops_state/BILLING_STATE.md", next_step="Create products in Play Console and configure server-side verification.")
    return StructuredResult(status="NOT_IMPLEMENTED", operation="verify purchase", component="billing",
      message="Google Play server-side receipt verification is not implemented in this scaffold.",
      succeeded=["billing config file exists"], failed=["verification implementation missing"], not_attempted=["grant entitlement"],
      evidence_path="ops_state/BILLING_STATE.md", next_step="Implement Google Play Developer API purchase/subscription verification.")
