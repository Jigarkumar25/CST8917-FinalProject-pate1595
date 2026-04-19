from datetime import timedelta
import azure.functions as func
import azure.durable_functions as df

app = df.DFApp(http_auth_level=func.AuthLevel.ANONYMOUS)


@app.function_name(name="ExpenseApprovalOrchestrator")
@app.orchestration_trigger(context_name="context")
def expense_approval_orchestrator(context: df.DurableOrchestrationContext):
    expense = context.get_input()

    validation_result = yield context.call_activity("validate_expense", expense)

    if not validation_result["is_valid"]:
        result = {
            "status": "validation_error",
            "message": validation_result["message"],
            "expense": expense
        }
        yield context.call_activity("send_notification", result)
        return result

    if expense["amount"] < 100:
        result = {
            "status": "approved",
            "message": "Expense auto-approved because amount is under $100.",
            "expense": expense
        }
        yield context.call_activity("send_notification", result)
        return result

    timeout_time = context.current_utc_datetime + timedelta(minutes=1)

    approval_event = context.wait_for_external_event("ManagerApproval")
    timeout_task = context.create_timer(timeout_time)

    winner = yield context.task_any([approval_event, timeout_task])

    if winner == approval_event:
        manager_decision = approval_event.result

        if isinstance(manager_decision, dict):
            decision_value = manager_decision.get("decision", "").lower()
        else:
            decision_value = str(manager_decision).lower()

        if decision_value == "approved":
            result = {
                "status": "approved",
                "message": "Manager approved the expense.",
                "expense": expense
            }
        else:
            result = {
                "status": "rejected",
                "message": "Manager rejected the expense.",
                "expense": expense
            }
    else:
        result = {
            "status": "escalated",
            "message": "No manager response received before timeout. Expense auto-approved and escalated.",
            "expense": expense
        }

    yield context.call_activity("send_notification", result)
    return result


@app.function_name(name="validate_expense")
@app.activity_trigger(input_name="expense")
def validate_expense(expense: dict):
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

    for field in required_fields:
        if field not in expense or expense[field] in [None, ""]:
            return {
                "is_valid": False,
                "message": f"Missing required field: {field}"
            }

    if expense["category"] not in valid_categories:
        return {
            "is_valid": False,
            "message": f"Invalid category: {expense['category']}"
        }

    try:
        expense["amount"] = float(expense["amount"])
    except Exception:
        return {
            "is_valid": False,
            "message": "Amount must be a valid number."
        }

    return {
        "is_valid": True,
        "message": "Validation passed."
    }


@app.function_name(name="send_notification")
@app.activity_trigger(input_name="result")
def send_notification(result: dict):
    status = result["status"]
    employee_email = result["expense"].get("employee_email", "unknown")
    message = result["message"]

    print(f"Notification sent to {employee_email}: [{status}] {message}")

    return {
        "notified": True,
        "employee_email": employee_email,
        "status": status
    }


@app.function_name(name="ExpenseApprovalHttpStart")
@app.route(route="orchestrators/ExpenseApprovalOrchestrator", methods=["POST"])
@app.durable_client_input(client_name="client")
async def http_start(req: func.HttpRequest, client):
    try:
        request_body = req.get_json()
    except ValueError:
        return func.HttpResponse("Invalid JSON body.", status_code=400)

    instance_id = await client.start_new("ExpenseApprovalOrchestrator", None, request_body)
    return client.create_check_status_response(req, instance_id)


@app.function_name(name="ManagerApprovalCallback")
@app.route(route="approve/{instanceId}", methods=["POST"])
@app.durable_client_input(client_name="client")
async def manager_approval_callback(req: func.HttpRequest, client):
    instance_id = req.route_params.get("instanceId")

    try:
        body = req.get_json()
    except ValueError:
        return func.HttpResponse("Invalid JSON body.", status_code=400)

    decision = body.get("decision")
    if decision not in ["approved", "rejected"]:
        return func.HttpResponse(
            "Decision must be 'approved' or 'rejected'.",
            status_code=400
        )

    await client.raise_event(instance_id, "ManagerApproval", decision)

    return func.HttpResponse(
        f"Manager decision '{decision}' sent to instance {instance_id}.",
        status_code=200
    )