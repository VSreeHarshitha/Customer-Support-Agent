from ai_agent.guardrails.validation import validate_input, validate_output


# Test 1: Valid input
query = "What is the return policy?"

print("\nTEST 1: Valid Input")
print(validate_input(query))


# Test 2: Valid output
response = "Customers can request returns within 7 calendar days."

print("\nTEST 2: Valid Output")
print(validate_output(response))


# Test 3: Invalid input
long_query = "Hello " * 200

print("\nTEST 3: Invalid Input")

try:
    validate_input(long_query)
except Exception as error:
    print("Validation Failed:", error)