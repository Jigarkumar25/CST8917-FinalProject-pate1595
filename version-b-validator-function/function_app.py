import json
import azure.functions as func

app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)


@app.function_name(name="validateExpense")
@app.route(route="validateExpense", methods=["POST"])
def validate_expense(req: func.HttpRequest) -> func.HttpResponse:
    try:
        data = req.get_json()
    except:
        return func.HttpResponse(
            json.dumps({"is_valid": False, "message": "Invalid JSON"}),
            mimetype="application/json",
            status_code=400
        )

    required_fields = [
        "employee_name",
        "employee_email",
        "amount",
        "category",
        "description",
        "manager_email"
    ]

    valid_categories = [
        "travel",
        "meals",
        "supplies",
        "equipment",
        "software",
        "other"
    ]

    # Check missing fields
    for field in required_fields:
        if field not in data or data[field] in ["", None]:
            return func.HttpResponse(
                json.dumps({
                    "is_valid": False,
                    "message": f"Missing required field: {field}"
                }),
                mimetype="application/json"
            )

    # Check category
    if data["category"] not in valid_categories:
        return func.HttpResponse(
            json.dumps({
                "is_valid": False,
                "message": f"Invalid category: {data['category']}"
            }),
            mimetype="application/json"
        )

    # Check amount
    try:
        float(data["amount"])
    except:
        return func.HttpResponse(
            json.dumps({
                "is_valid": False,
                "message": "Amount must be a number"
            }),
            mimetype="application/json"
        )

    return func.HttpResponse(
        json.dumps({
            "is_valid": True,
            "message": "Validation passed"
        }),
        mimetype="application/json"
    )