# SQL injection (PortSwigger Web Security Academy)

**Date:** 25.12.2026 · 
Learning Journey + Labs Solved

## Goal
Understanding the what an SQLI vulnerability is how it is exploited what it affects and how to Prevent it
## What it is


## How I found / exploited it (labs)
Labs tended to give a specific area and type of injection to execute based on the learning path it makes it pretty easy to exploit.

## Types of SQLi
In-band SQLi:
Gather data and display the data in the same communication channel

Error-based SQLi:
Errors are used to determine information about the database used table structure

UNION-based SQLi:
It levrages UNION Select to read additional data from other Tables.

Inferential(Blind) SQLi:
In this case there is no immidiate or direct response from a database but trough it the attacker can observe behaviour or can potentially insert malicous code that will be executed later on.

Time-based Blind SQLi:
The attacker uses time passed between request and response to determine weather or not the request sent was succsefull or not.
This can tell the attacker weather the request reached or maybe even been processed in the databank

	
## How it works
Usually due to unescaped/unparsed character strings being able to be entered in an App or Web Interface that are then directly passed onto the SQL Statement, this allows the statement to be modified sections of a statement to be made invalid or added to.

## How to fix it
Error-based SQLi: 
Can be prevented by not displaying error messages on a live site comming directly from the databank, while this can be usefull during development it should always be disabled in a live enviroment.

## ABAP link
Same bug = dynamic `WHERE (lv_cond)` built from input.
- Unsafe: concatenate input into the WHERE string.
- Safe: host variable `WHERE carrid = @iv_input` (the `@` = always a value).
- Dynamic names: `CL_ABAP_DYN_PRG` (quote / check_table_name_str). Same for ADBC.

## Sources
- PortSwigger Web Security Academy — SQL injection
https://www.acunetix.com/websitesecurity/sql-injection2/
