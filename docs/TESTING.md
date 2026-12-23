# Tests

```bash
python -m unittest discover -s tests
```

Every schema has at least one example in `conformance/accept` and one in `conformance/reject`; the file name starts with the schema name. The tests check all of them, that every required field is required, that the TypeScript types match the schemas and that [CONTRACTS.md](CONTRACTS.md) names every schema and channel.
