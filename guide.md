# Home Insurance Project -- Flask and FastAPI Swagger UI Testing Guide

This guide shows how to start both applications, test every endpoint
through Swagger UI, and verify the saved records in MySQL.

## 1. Application URLs

  --------------------------------------------------------------------------------------
  Application      Purpose                           Port Swagger UI
  ---------------- ---------------- --------------------- ------------------------------
  Flask            Homeowner and                     5002 `http://127.0.0.1:5002/docs`
                   home                                   
                   registration                           

  FastAPI          Home insurance                    8002 `http://127.0.0.1:8002/docs`
                   policies                               
  --------------------------------------------------------------------------------------

Run Flask and FastAPI in separate terminals.

## 2. Activate the project environment

In both terminals, go to the project root (the folder containing
`insurance/`) and activate your virtual environment:

``` bash
cd ~/training/day10/home-insurance
source /root/dataengenv/bin/activate
```

If your project or virtual environment is in a different location, use
its actual path.

## 3. Start Flask

In Terminal 1:

``` bash
python -m insurance.flask_app
```

Open Flask Swagger UI:

`http://127.0.0.1:5002/docs`

For this URL, your Flask app must use Flask-OpenAPI3 with
`doc_prefix="/docs"`. Its default documentation URL is usually
`/openapi` if you have not changed the prefix.

**Important:** Your earlier Flask code used an ordinary Flask
`Blueprint`. To appear in Flask-OpenAPI3 Swagger UI, the routes need to
be registered through its OpenAPI-aware routing, such as `APIBlueprint`
and `app.register_api(...)`. Changing only `Flask(__name__)` to
`OpenAPI(__name__)` will not automatically document ordinary Blueprint
routes.

## 4. Start FastAPI

In Terminal 2:

``` bash
python -m uvicorn insurance.fastapi_app:app --reload --port 8002
```

Open FastAPI Swagger UI:

`http://127.0.0.1:8002/docs`

FastAPI generates its OpenAPI documentation automatically from its
registered endpoints and Pydantic models.

------------------------------------------------------------------------

# Part A -- Test Flask using Swagger UI

For each endpoint: 1. Expand the endpoint. 2. Click **Try it out**. 3.
Enter the request body or parameter values. 4. Click **Execute**. 5.
Check the response code and response body.

## 5. Flask: Create a homeowner

**Method:** `POST`\
**Path:** `/owners`\
**Purpose:** Creates a homeowner.

In Swagger UI, expand `POST /owners`, click **Try it out**, and enter:

``` json
{
  "name": "Aarav Sharma",
  "email": "aarav.sharma@example.com"
}
```

Click **Execute**.

These fields match the `OwnerCreate` model shown in your route code. If
your Pydantic schema requires additional fields, include the fields
shown by Swagger.

**Expected status:** `201 Created`

Example response:

``` json
{
  "id": 1,
  "name": "Aarav Sharma",
  "email": "aarav.sharma@example.com"
}
```

Copy the returned `id`. Use it as `owner_id` in the next request.

**Duplicate-email test:** Execute the same request again with the same
email.

Expected status: `409 Conflict`

``` json
{
  "detail": "Email already registered"
}
```

Other possible status: `422` for invalid input.

## 6. Flask: Add a home to a homeowner

**Method:** `POST`\
**Path:** `/owners/{owner_id}/homes`\
**Purpose:** Registers a home for an existing homeowner.

In Swagger UI: 1. Expand `POST /owners/{owner_id}/homes`. 2. Click **Try
it out**. 3. Enter the `owner_id` returned by the previous endpoint. 4.
Enter this request body:

``` json
{
  "address": "12 Park Street",
  "city": "Chennai",
  "rebuild_value": 4500000
}
```

5.  Click **Execute**.

**Expected status:** `201 Created`

Example response:

``` json
{
  "id": 1,
  "owner_id": 1,
  "address": "12 Park Street",
  "city": "Chennai",
  "rebuild_value": "4500000.00"
}
```

Copy the returned home `id`. You will need it when creating a policy in
FastAPI.

**Non-existing homeowner test:** Try an owner ID such as `999999`.

Expected status: `404 Not Found`

``` json
{
  "detail": "Homeowner not found"
}
```

## 7. Flask: Get a homeowner and their homes

**Method:** `GET`\
**Path:** `/owners/{owner_id}`

In Swagger UI: 1. Expand `GET /owners/{owner_id}`. 2. Click **Try it
out**. 3. Enter the homeowner ID created earlier. 4. Click **Execute**.

**Expected status:** `200 OK`

Example response:

``` json
{
  "id": 1,
  "name": "Aarav Sharma",
  "email": "aarav.sharma@example.com",
  "homes": [
    {
      "id": 1,
      "owner_id": 1,
      "address": "12 Park Street",
      "city": "Chennai",
      "rebuild_value": "4500000.00",
      "active_policy_number": null
    }
  ]
}
```

The actual values depend on your database. `active_policy_number` is
`null` if the home does not yet have an active policy.

## 8. Flask: Get all homes or filter by city

**Method:** `GET`\
**Path:** `/homes`

### Get all homes

1.  Expand `GET /homes`.
2.  Click **Try it out**.
3.  Leave the optional `city` query parameter empty.
4.  Click **Execute**.

### Filter by city

1.  Click **Try it out**.
2.  Enter `Chennai` in the `city` query parameter.
3.  Click **Execute**.

The request filters homes by city.

**Expected status:** `200 OK`

Example response:

``` json
[
  {
    "id": 1,
    "owner_id": 1,
    "address": "12 Park Street",
    "city": "Chennai",
    "rebuild_value": "4500000.00"
  }
]
```

------------------------------------------------------------------------

# Part B -- Test FastAPI policy endpoints using Swagger UI

Open:

`http://127.0.0.1:8002/docs`

For each endpoint: 1. Expand the endpoint. 2. Click **Try it out**. 3.
Enter the path or query parameter values. 4. Enter the JSON body if the
endpoint requires one. 5. Click **Execute**. 6. Check the response code
and response body.

**Important:** First create a homeowner and home using Flask. The policy
must be linked to an existing home. Use the actual `home_id` returned by
Flask; do not assume it will be `1`.

## 9. FastAPI: Create a policy for a home

**Method:** `POST`\
**Path:** `/homes/{home_id}/policies`\
**Purpose:** Creates an insurance policy for an existing home.

In Swagger UI: 1. Expand `POST /homes/{home_id}/policies`. 2. Click
**Try it out**. 3. Enter the home ID returned by Flask's
`POST /owners/{owner_id}/homes`. 4. Enter this request body:

``` json
{
  "policy_number": "POL001",
  "sum_insured": 500000
}
```

5.  Click **Execute**.

**Expected status:** `201 Created`

Example response:

``` json
{
  "id": 1,
  "home_id": 1,
  "policy_number": "POL001",
  "sum_insured": "500000.00",
  "annual_premium": "1500.00",
  "status": "ACTIVE"
}
```

The IDs depend on your database. Copy the returned policy `id` for the
next endpoints.

### Important points about the request

-   Send `policy_number`.
-   Send `sum_insured`.
-   Do **not** send `annual_premium`; the backend calculates it.
-   The `home_id` goes in the path parameter, not in the JSON body.
-   `sum_insured` must not be greater than the home's `rebuild_value`.
-   The home must already exist.
-   Only one ACTIVE policy is allowed for a home.
-   The policy number must be unique.

The premium is calculated by the backend as 0.3% of the sum insured,
with a minimum premium of �1,000. For a sum insured of �500,000, 0.3% is
�1,500, so the example premium is `1500.00`.

### Test invalid policy cases

**A. Home does not exist**

Use a home ID such as `999999` in the path.

Expected status: `404 Not Found`.

**B. Sum insured is greater than rebuild value**

If the home's rebuild value is `4500000`, try:

``` json
{
  "policy_number": "POL002",
  "sum_insured": 5000000
}
```

Expected: request rejected because the sum insured exceeds the home's
rebuild value.

**C. Try creating another active policy for the same home**

After successfully creating `POL001`, try another policy for the same
home:

``` json
{
  "policy_number": "POL002",
  "sum_insured": 400000
}
```

Expected status: `409 Conflict`, because that home already has an ACTIVE
policy.

**D. Duplicate policy number**

Try a policy number that already exists, such as `POL001`, for another
eligible home.

Expected: request rejected because policy numbers must be unique.

## 10. FastAPI: Get all policies

**Method:** `GET`\
**Path:** `/policies`\
**Purpose:** Retrieves policies. The endpoint supports optional
`owner_id` and `status` filters.

### Get all policies

1.  Expand `GET /policies`.
2.  Click **Try it out**.
3.  Leave both optional filters empty.
4.  Click **Execute**.

Example response:

``` json
[
  {
    "id": 1,
    "home_id": 1,
    "policy_number": "POL001",
    "sum_insured": "500000.00",
    "annual_premium": "1500.00",
    "status": "ACTIVE"
  }
]
```

### Filter by homeowner ID

1.  Click **Try it out**.
2.  Enter the homeowner ID in `owner_id`.
3.  Leave `status` empty.
4.  Click **Execute**.

Example: `owner_id = 1`.

### Filter by policy status

1.  Click **Try it out**.
2.  Enter `ACTIVE` in the `status` parameter.
3.  Click **Execute**.

Example: `status = ACTIVE`.

### Filter by both owner and status

Enter:

-   `owner_id`: `1`
-   `status`: `ACTIVE`

Click **Execute** to retrieve active policies belonging to that
homeowner.

The list response contains policy information. It may omit `city` and
`owner_name`, which are included in the policy detail response.

## 11. FastAPI: Get one policy by ID

**Method:** `GET`\
**Path:** `/policies/{policy_id}`\
**Purpose:** Retrieves one policy by its ID.

In Swagger UI: 1. Expand `GET /policies/{policy_id}`. 2. Click **Try it
out**. 3. Enter the policy ID returned by the create-policy endpoint. 4.
Click **Execute**.

Example: `policy_id = 1`.

Example response:

``` json
{
  "id": 1,
  "home_id": 1,
  "policy_number": "POL001",
  "sum_insured": "500000.00",
  "annual_premium": "1500.00",
  "status": "ACTIVE",
  "city": "Chennai",
  "owner_name": "Aarav Sharma"
}
```

The actual response may contain additional fields depending on your
response schema.

**Test a missing policy:** Enter a policy ID that does not exist, such
as `999999`. The API should return `404 Not Found`.

## 12. FastAPI: Cancel a policy

**Method:** `PATCH`\
**Path:** `/policies/{policy_id}/cancel`\
**Purpose:** Changes the policy status to `CANCELLED`. The policy record
is not deleted.

In Swagger UI: 1. Expand `PATCH /policies/{policy_id}/cancel`. 2. Click
**Try it out**. 3. Enter the policy ID created earlier. 4. If Swagger
shows a request body, fill it as shown. If no body is shown, do not add
one. 5. Click **Execute**.

The expected result is a successful response showing the policy as
cancelled, with status `CANCELLED`.

### Verify cancellation

After cancelling: 1. Open `GET /policies/{policy_id}`. 2. Click **Try it
out**. 3. Enter the same policy ID. 4. Click **Execute**. 5. Check that
the status is now `CANCELLED`.

The policy remains in the database. It is not deleted.

Trying to cancel an already cancelled policy should be rejected by the
service.

------------------------------------------------------------------------

# Part C -- Verify data in MySQL

Both applications use the project's configured database connection.
Check the same database configured in `.env` and
`insurance/config/database.py`.

## 13. Find the database name

Open `.env` and find the database connection URL. A MySQL SQLAlchemy URL
often looks like:

``` text
mysql+pymysql://USERNAME:PASSWORD@HOST:PORT/DATABASE_NAME
```

Use your actual database name and credentials. Do not share your
password.

## 14. Connect to MySQL

If the MySQL command-line client is available:

``` bash
mysql -u YOUR_USERNAME -p -h YOUR_HOST
```

Enter your password when prompted. Then select the project database:

``` sql
SHOW DATABASES;
USE YOUR_DATABASE_NAME;
```

Replace `YOUR_DATABASE_NAME` with the real database name from `.env`.

## 15. Check tables and columns

``` sql
SHOW TABLES;
DESCRIBE Homeowner;
DESCRIBE Home;
DESCRIBE Policy;
```

Use the exact table and column names shown by your database. Table-name
casing can vary by server configuration.

## 16. Check homeowners

``` sql
SELECT * FROM Homeowner;
```

Find the test homeowner:

``` sql
SELECT * FROM Homeowner
WHERE email = 'aarav.sharma@example.com';
```

## 17. Check homes

``` sql
SELECT * FROM Home;
```

Check homes for a homeowner:

``` sql
SELECT * FROM Home
WHERE owner_id = 1;
```

Check homes in Chennai:

``` sql
SELECT * FROM Home
WHERE city = 'Chennai';
```

Replace `1` with the actual homeowner ID returned by Swagger.

## 18. Check policies

``` sql
SELECT * FROM Policy;
```

Check a policy by its policy number:

``` sql
SELECT * FROM Policy
WHERE policy_number = 'POL001';
```

Check policies linked to one home:

``` sql
SELECT * FROM Policy
WHERE home_id = 1;
```

Check the policy status after cancellation:

``` sql
SELECT policy_number, status
FROM Policy
WHERE policy_number = 'POL001';
```

After a successful cancellation, the status should be `CANCELLED`.

Use the actual table and column names shown by `DESCRIBE Policy;` if
they differ.

## 19. View homeowners and their homes together

If your tables use `Homeowner.owner_id` and `Home.owner_id`, run:

``` sql
SELECT
    o.owner_id,
    o.name,
    o.email,
    h.home_id,
    h.address,
    h.city,
    h.rebuild_value
FROM Homeowner o
LEFT JOIN Home h
    ON o.owner_id = h.owner_id;
```

Adjust the column names if your actual models use different names.

------------------------------------------------------------------------

# Part D -- Complete end-to-end testing order

Follow this order to test the full project:

1.  Start Flask in Terminal 1 on port `5002`.
2.  Start FastAPI in Terminal 2 on port `8002`.
3.  Open Flask Swagger UI: `http://127.0.0.1:5002/docs`.
4.  Execute Flask `POST /owners` with the homeowner JSON.
5.  Copy the returned homeowner ID.
6.  Execute Flask `POST /owners/{owner_id}/homes` using that ID and the
    home JSON.
7.  Copy the returned home ID.
8.  Execute Flask `GET /owners/{owner_id}` to see the homeowner and
    their homes.
9.  Execute Flask `GET /homes` to see all homes.
10. Execute Flask `GET /homes` with `city=Chennai` to test filtering.
11. Open FastAPI Swagger UI: `http://127.0.0.1:8002/docs`.
12. Execute FastAPI `POST /homes/{home_id}/policies` using the home ID
    returned by Flask and the policy JSON shown in this guide.
13. Copy the returned policy ID.
14. Execute FastAPI `GET /policies` to see all policies.
15. Execute FastAPI `GET /policies` with `owner_id` and/or
    `status=ACTIVE` to test filtering.
16. Execute FastAPI `GET /policies/{policy_id}` to see the policy
    details.
17. Execute FastAPI `PATCH /policies/{policy_id}/cancel` to test
    cancellation.
18. Execute FastAPI `GET /policies/{policy_id}` again to verify the
    status is `CANCELLED`.
19. Run the MySQL SELECT queries to verify homeowner, home and policy
    records.

## 20. Common errors

  ----------------------------------------------------------------------------------
  Error                              Meaning                 What to check
  ---------------------------------- ----------------------- -----------------------
  `404` on `/docs` for Flask         Flask documentation     Check
                                     prefix may not be       `doc_prefix="/docs"`
                                     configured              and Flask-OpenAPI3
                                                             setup

  `404` on a policy endpoint         Policy or home ID does  Use IDs returned by
                                     not exist               earlier requests

  `405 Method Not Allowed`           Wrong HTTP method       Use the method
                                                             displayed in Swagger;
                                                             cancellation uses PATCH

  `422 Unprocessable Entity`         Request body or         Match the Pydantic
                                     parameter failed        schema shown in Swagger
                                     validation              

  `409 Conflict`                     Duplicate policy number Check existing policy
                                     or another active       records
                                     policy exists for the   
                                     home                    

  `Connection refused`               Application is not      Start the relevant app
                                     running on that port    in its terminal

  `ModuleNotFoundError: insurance`   Command was run from    Run commands from the
                                     the wrong directory     project root

  `500 Internal Server Error`        Unexpected application  Check the terminal
                                     or database error       running that
                                                             application
  ----------------------------------------------------------------------------------

## 21. Important reminders

-   Flask Swagger UI: `http://127.0.0.1:5002/docs`.
-   FastAPI Swagger UI: `http://127.0.0.1:8002/docs`.
-   Run both applications in separate terminals.
-   Create the homeowner and home through Flask before creating a policy
    through FastAPI.
-   Use the IDs returned by Swagger responses. Do not assume IDs will
    always start at `1`.
-   For policy creation, send `policy_number` and `sum_insured`. The
    backend calculates `annual_premium`.
-   For policy cancellation, use `PATCH /policies/{policy_id}/cancel`,
    not POST.
-   Cancellation changes the status to `CANCELLED`; it does not delete
    the policy.
-   Use the request schemas displayed in Swagger UI if your
    implementation includes additional fields.
-   Verify saved data by querying the same MySQL database configured in
    the project.
