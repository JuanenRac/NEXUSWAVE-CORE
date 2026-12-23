# Security

* Validation says that a message has the right shape. It says nothing about who sent it: these contracts carry no authentication.
* The checker does not limit size or depth. A program that reads messages from a network limits the bytes before parsing.
* `additionalProperties: false` refuses unknown fields, but `payload`, `values`, `limits`, `metrics` and `arguments` are free objects: whoever uses them checks their content.
* A command carries `request_id` and `expires_ms`; refusing repeated or expired ones is the work of the receiver.
