from guardrails import Guard, OnFailAction
from guardrails_ai.valid_length import ValidLength


# Input Guard
input_guard = Guard().use(
    ValidLength(
        min=1,
        max=1000,
        on_fail=OnFailAction.EXCEPTION
    )
)


# Output Guard
output_guard = Guard().use(
    ValidLength(
        min=1,
        max=10000,
        on_fail=OnFailAction.EXCEPTION
    )
)


# Validate Customer Input
def validate_input(query):

    result = input_guard.validate(query)

    return result.validated_output


# Validate Agent Response
def validate_output(response):

    result = output_guard.validate(response)

    return result.validated_output