# Git Commit Message Instructions

You must generate commit messages following the Conventional Commits specification.

## Structure
- Format: <type>(<scope>): <short summary>
- Provide a blank line followed by a bulleted body if changes are complex.

## Rules
1. **Types**: Use only `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, or `chore`.
2. **Scope**: Include the affected module or component name in lowercase parentheses.
3. **Subject Line**: 
   - Use lowercase letters.
   - Use the imperative mood (e.g., "add", not "added").
   - Max 50 characters.
   - Do not end with a period.
4. **Body**: Max 72 characters per line. Detail *what* changed and *why*, not *how*.
