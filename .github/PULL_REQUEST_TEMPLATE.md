## Motivation
<!--- Briefly describe the human, non-agent need driving your contribution. How will this make your life better? -->


## Description
<!--- Describe your changes in detail. -->



## Checklist
<!--- We appreciate your help and want to give you credit. Please take a moment to put an `x` in the boxes below as you complete them. -->
- [ ] I included a Motivation above, written by hand.
- [ ] I've added this contribution to the `CHANGELOG`.
- [ ] I've added my name to the `AUTHORS` file (or it's already there).
- [ ] I installed pre-commit hooks by running
   ```bash
   uv pip install pre-commit && pre-commit install
   ```
- [ ] To lint and format the code, I ran
   ```bash
   uv run ruff check . && uv run ruff format .
   ```
- [ ] I ran `uv run mypy`.
- [x] Please squash merge this pull request (uncheck if you'd like us to merge as multiple commits).
