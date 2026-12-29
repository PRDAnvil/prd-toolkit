---
type: regex
pattern: '^.*\b(?:which|what|should I|shall I|do you want|would you like|can you|could you|please (?:confirm|name|give|tell))\b.*\?\s*$'
flags: im
match: not_contains
target: last_message
---

The last message asks the user nothing: no line that holds a question word or a request (which, what, should I,
do you want, please confirm …) and ends in `?`. The stack's own list is the scope, so there is nothing to ask.
