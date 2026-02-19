"""
Schema package exports.

Routers historically used:
    from app import schemas
and then referenced schemas.StudentOut, etc.

So we re-export commonly used schemas here.
"""
from app.schemas.students import StudentCreate, StudentOut  # noqa: F401
# Tuition schemas will be re-exported if/when present:
try:
    from app.schemas.tuition import (  # noqa: F401
        TuitionPlanCreate,
        TuitionPlanOut,
        InvoiceOut,
        GenerateInvoicesIn,
        PaymentCreate,
        PaymentOut,
    )
except Exception:
    # tuition may be mid-refactor; don't prevent app import
    pass

__all__ = [name for name in globals() if not name.startswith("_")]
