# SQL injection (PortSwigger Web Security Academy)

**Date:** <16.12.2026> · Apprentice labs solved + UNION attacks

## Goal
Understand SQL injection: how to find it, how to exploit it, how to fix it,
and where it shows up in ABAP.

## What it is


## How I found / exploited it (labs)


## How to fix it


## ABAP link
Same bug = dynamic `WHERE (lv_cond)` built from input.
- Unsafe: concatenate input into the WHERE string.
- Safe: host variable `WHERE carrid = @iv_input` (the `@` = always a value).
- Dynamic names: `CL_ABAP_DYN_PRG` (quote / check_table_name_str). Same for ADBC.

## Sources
- PortSwigger Web Security Academy — SQL injection
