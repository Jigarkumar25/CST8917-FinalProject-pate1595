# CST8917 Final Project — Expense Approval Workflow

## Name: Jigar Patel  
## Student Number: pate1595  
## Course: CST8917 — Serverless Applications  
## Date: 16th  April 2026  

---

# Version A — Durable Functions Summary

## Description
Version A of the project was implemented using Azure Durable Functions. This approach follows a code-first orchestration model where the workflow logic is written using an orchestrator function and multiple activity functions. The system processes expense requests, validates input, applies business rules, and handles manager approval using the Human Interaction pattern.

## Design Decisions
- Used **orchestrator function** to control workflow execution
- Used **activity functions** for validation, processing, and notifications
- Implemented **Human Interaction pattern** using external events for manager approval
- Used **durable timer** to handle timeout and escalation
- Used **HTTP trigger** to simulate manager response

## Challenges
- Initial setup was more complex compared to Logic Apps
- Required understanding of orchestrator patterns and asynchronous workflows
- Debugging required checking logs instead of visual flow
- Writing and structuring code correctly took more time

---

# Version B — Logic Apps Summary

## Description
Version B was implemented using Azure Logic Apps and Service Bus. This approach uses a visual workflow to process expense requests. The Logic App receives messages from a Service Bus queue, processes them using conditions and delay actions, and sends results to a Service Bus topic and email notifications.

## Approach for Manager Approval
Since Logic Apps does not support the Human Interaction pattern directly, manager approval was simulated using conditional logic. After a delay step representing a waiting period, the system evaluates the `description` field:
- "approve" → Manager Approved  
- "reject" → Rejected  
- Any other value → Escalated  

This approach allows the workflow to represent different outcomes without requiring real user interaction.

## Design Decisions
- Used **Service Bus queue** for input messages
- Used **Service Bus topic** for output results
- Used **Parse JSON** for request processing
- Used **conditions** for business rules
- Used **Delay action** to simulate timeout
- Used **email connector** for notifications

## Challenges
- No native support for human interaction pattern
- Testing required deploying to Azure
- Debugging required checking run history step by step
- Handling encoded Service Bus messages required extra processing (base64 decoding)

---

# Part 3: Comparison Analysis

## 1. Development Experience

In this project, both Durable Functions and Logic Apps were used to build the same workflow, but the development experience was quite different.

Logic Apps was faster to build. The drag and drop interface made it easy to create the workflow visually. Adding steps like conditions, delay, and email actions was straightforward. It was also easier to see the flow clearly, which helped in understanding the logic quickly. However, debugging in Logic Apps was not always easy. When something failed, it required checking each step manually in run history.

Durable Functions took more time to build because it required coding. Writing the orchestrator, activity functions, and handling inputs needed more effort. However, once the code was written, it gave more confidence that the logic was correct. Since everything was written in code, it was easier to control the flow and avoid mistakes.

Overall, Logic Apps was faster and easier to start, but Durable Functions gave better control and confidence in correctness.

---

## 2. Testability

Durable Functions was much easier to test. It could be run locally using Azure Functions Core Tools. This allowed testing the workflow without deploying to Azure every time. It was also possible to write automated tests for individual functions and the orchestration logic. This made debugging and validation more reliable.

Logic Apps was harder to test. It mostly required deployment to Azure before testing. Each test required sending a message to Service Bus and checking the results in the portal. There was no simple way to run it locally or automate tests. Testing was mostly manual.

Because of this, Durable Functions provided a better testing experience, especially for repeated or automated testing scenarios.

---

## 3. Error Handling

Durable Functions provided more control over error handling. In code, it was possible to add try catch blocks, implement retry logic, and control what happens when a failure occurs. For example, if an activity failed, the orchestrator could retry it or handle the error in a custom way. This made the system more flexible and reliable.

Logic Apps also supports error handling, but it is more limited and configuration based. It uses features like retry policies and run after conditions. While this works for simple cases, it is not as flexible as writing custom logic in code. Complex error handling can become difficult to manage visually.

Overall, Durable Functions gave more control over failures and recovery, while Logic Apps provided simpler but less flexible options.

---

## 4. Human Interaction Pattern

This was the biggest difference between the two approaches.

Durable Functions handled the manager approval step very naturally. It used the Human Interaction pattern, where the workflow can pause and wait for an external event, such as a manager’s decision. The orchestration stays active and resumes when the response is received. This is very close to real world behavior.

Logic Apps does not support this pattern directly. In this project, the manager approval was simulated using conditions and a delay step. The workflow waited for a fixed time and then checked the description field to decide whether it was approved, rejected, or escalated. This is only a simulation and not a true interaction.

Because of this, Durable Functions was much more natural and realistic for handling human decisions, while Logic Apps required a workaround.

---

## 5. Observability

Logic Apps provided better observability. The Azure portal shows a visual run history where each step can be expanded and inspected. It is easy to see which step succeeded or failed. This made debugging very clear and user friendly.

Durable Functions also provides monitoring through logs and Application Insights, but it is less visual. Understanding the execution flow requires reading logs and tracking function calls. This can be harder, especially for beginners.

Overall, Logic Apps made it easier to monitor runs and diagnose problems because of its visual interface.

---

## 6. Cost

To estimate cost, the following assumptions were made:

- Each expense request triggers one workflow execution
- Logic Apps uses consumption plan
- Durable Functions uses consumption plan
- Basic actions like condition, delay, and email are included

### At 100 expenses per day

Logic Apps cost is very low because charges are per action. With a small number of executions, cost remains minimal.

Durable Functions also costs very little since execution time and storage usage are low.

Both approaches are very cheap at this scale, with only a few dollars per month.

### At 10,000 expenses per day

Logic Apps cost increases significantly because each action is billed separately. With multiple steps per workflow, total cost becomes higher.

Durable Functions is more cost efficient because it charges based on execution time and resources used, not per step. Even with higher volume, it scales better in cost.

At higher scale, Durable Functions becomes more economical, while Logic Apps becomes more expensive due to per action pricing.

---

## Comparison Summary

| Dimension | Durable Functions | Logic Apps |
|----------|-----------------|------------|
| Development | Slower but more control | Faster and easier |
| Testability | Local + automated testing | Manual testing only |
| Error Handling | Flexible, code-based | Limited, configuration-based |
| Human Interaction | Fully supported | Simulated using delay |
| Observability | Logs-based | Visual run history |
| Cost | More efficient at scale | Higher cost at scale |

## Recommendation

If I had to build this system for production, I would choose Durable Functions.

Durable Functions provides better control over workflow logic, error handling, and scalability. It supports the Human Interaction pattern naturally, which is important for real approval workflows. It also allows local testing and automated testing, which improves reliability and development efficiency. At higher workloads, it is also more cost effective.

However, I would choose Logic Apps in certain situations. If the workflow is simple, does not require complex logic, and needs to be built quickly, Logic Apps is a good choice. It is especially useful for teams with less programming experience because of its visual interface. It also provides excellent monitoring and is easy to integrate with Azure services.

In summary, Durable Functions is better for complex, production ready systems with human interaction and scalability needs, while Logic Apps is better for simple workflows, quick development, and easy monitoring.

---

# References

- Microsoft. Azure Logic Apps Documentation  
  https://learn.microsoft.com/en-us/azure/logic-apps/

- Microsoft. Azure Durable Functions Documentation  
  https://learn.microsoft.com/en-us/azure/azure-functions/durable/

- Microsoft. Azure Service Bus Documentation  
  https://learn.microsoft.com/en-us/azure/service-bus-messaging/

- Azure Pricing Calculator  
  https://azure.microsoft.com/pricing/calculator/

---

# AI Disclosure

AI tools (ChatGPT) were used to assist with understanding concepts, structuring the report, and generating explanations. All implementation, testing, and validation of the workflow were completed independently.