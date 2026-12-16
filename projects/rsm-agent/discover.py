# discover.py: look up a function module's parameters or a table's columns
# Usage:
#   uv run discover.py TH_USER_LIST          -> parameters of a function module
#   uv run discover.py --table APQI          -> columns of a table
import sys

from sap_connection import connect, load_config


def show_function(conn, name):
    description = conn.get_function_description(name)
    for param in description.parameters:
        print(f"{param['direction']:<14} {param['name']:<30} {param['parameter_type']}")
        # tables and structures: also show their columns
        type_info = param.get("type_description")
        if type_info is not None:
            for field in type_info.fields:
                print(f"{'':<17}- {field['name']:<28} {field['field_type']} {field['nuc_length']}")


def show_table(conn, name):
    result = conn.call("RFC_READ_TABLE", QUERY_TABLE=name, NO_DATA="X")
    for field in result["FIELDS"]:
        print(f"{field['FIELDNAME']:<30} {field['TYPE']} {field['LENGTH']:>6}  {field['FIELDTEXT']}")


if len(sys.argv) < 2:
    sys.exit("Usage: uv run discover.py FUNCTION_NAME   or   uv run discover.py --table TABLE_NAME")

config = load_config()
system_name, system_info = next(iter(config["systems"].items()))  # first system in the file
conn = connect(system_name, system_info)

if sys.argv[1] == "--table":
    show_table(conn, sys.argv[2])
else:
    show_function(conn, sys.argv[1])

conn.close()