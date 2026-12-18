# Requirements Verification Questions - Module 1

## Question 1: What should happen if Gemini returns no text?
Some API calls succeed but return an empty text field. Should we:

**A)** Return an empty string in the "reply" field (my recommendation)  
**B)** Treat it as an error and retry  
**C)** Return a default message like "No response received"  
**D)** Other (please describe)

**Why I recommend A:** The docstring says to return "" if there is no text, and an empty answer isn't necessarily an API failure—it's just what Gemini gave us. The handler can decide what to show the user.

[Answer]:C
---

## Question 2: Which exceptions should trigger a retry?
When Gemini's client throws an exception, we retry. Should we retry on:

**A)** All exceptions (my recommendation)  
**B)** Only network-related exceptions (like timeouts, 503 errors)  
**C)** Only specific Google API exceptions  
**D)** Other (please describe)

**Why I recommend A:** The tenacity decorator will catch any exception from the call, and retrying makes sense for temporary issues like overload, network problems, or rate limits. Permanent errors (like bad API key) will fail all 3 times and raise `GeminiAPIError` anyway.

[Answer]:A

---

## Question 3: Should we log each retry attempt?
When a call fails and we retry, should we:

**A)** Log each attempt with the error (at INFO level)  
**B)** Log each attempt at DEBUG level  
**C)** Only log the final failure (my recommendation)  
**D)** Other (please describe)

**Why I recommend C:** The logger is already set up in the module. For a student's local desk, noisy retry logs might be confusing. The handler already logs successes and final failures, so that's enough visibility.

[Answer]:C

---

## Question 4: How should duration be measured?
The function returns how long the call took. Should "duration" include:

**A)** Only the successful call's time  
**B)** The total time including all retries and waits (my recommendation)  
**C)** Other (please describe)

**Why I recommend B:** The user cares about the total wait time, not just the last attempt. Measuring from the start of the function to the end captures the real cost.

[Answer]:B

---

## Question 5: What message should GeminiAPIError contain?
After 3 failures, we raise `GeminiAPIError`. The message should be:

**A)** A generic message like "Gemini API unavailable after 3 attempts" (my recommendation)  
**B)** The specific error from the last attempt  
**C)** A list of all 3 errors  
**D)** Other (please describe)

**Why I recommend A:** The handler turns this into a friendly message for the user. A short, generic message is enough. If we need debugging details, they're in the logs.

[Answer]:A

---

## Assumptions I'm making:
1. The `genai.Client` and `generate_content` API match what the docstring describes
2. The response object has a `.text` attribute and a `.usage_metadata` with the three token count fields
3. The `@traceable` decorator doesn't interfere with tenacity's retry decorator
4. The wait times (1-4 seconds) are reasonable for a local service desk
5. The key in `.env` is valid when the student runs the live tests
