# Integration tests

Run the wrapper tests locally from the repository root:

```bash
python -m unittest discover -s tests -p "test_*.py" -v
node --test tests/pr-comment.test.js
```

The Python tests cover exact base/head snapshot export, workspace isolation, empty findings, findings, and malformed/inconsistent report failures. The Node tests use mocked GitHub API methods and cover comment creation, idempotent update, insufficient permissions, and unexpected API errors. They never post to a real pull request.

The core boundary test is opt-in locally. Install the same pinned release used by CI, then run:

```bash
python -m pip install "git+https://github.com/maksdeb-g/StaleMate.git@v0.1.1"
RUN_CORE_INTEGRATION=1 python -m unittest tests/test_core_integration.py -v
```

GitHub Actions runs the wrapper tests and the real CLI boundary test on pushes and pull requests. The integration job uses the published `v0.1.1` core tag, so it exercises the package installation and CLI contract without opening a production pull request or publishing comments.
