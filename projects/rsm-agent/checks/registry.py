# checks/registry.py: the list of all RSM checks, in the order of the RSM routine.
# Used by run_checks.py (terminal) and mcp_server.py (AI agent).
from checks.sm50 import check_sm50
from checks.sm13 import check_sm13
from checks.sm21 import check_sm21
from checks.sm37 import check_sm37
from checks.stms import check_stms
from checks.sm12 import check_sm12
from checks.sm04 import check_sm04
from checks.sp01 import check_sp01
from checks.sm35 import check_sm35
from checks.st22 import check_st22
from checks.st03n import check_st03n
from checks.st02 import check_st02
from checks.st06 import check_st06
from checks.sm58 import check_sm58
from checks.qrfc import check_smq1, check_smq2

CHECKS = {
    "SM50": check_sm50,
    "SM13": check_sm13,
    "SM21": check_sm21,
    "SM37": check_sm37,
    "STMS_IMPORT": check_stms,
    "SM12": check_sm12,
    "SM04": check_sm04,
    "SP01": check_sp01,
    "SM35": check_sm35,
    "ST22": check_st22,
    "ST03N": check_st03n,
    "ST02": check_st02,
    "ST06": check_st06,
    "SM58": check_sm58,
    "SMQ2": check_smq2,
    "SMQ1": check_smq1,
}

# Checks that can't be automated and stay manual (see README)
MANUAL_CHECKS = ["DBACOCKPIT"]