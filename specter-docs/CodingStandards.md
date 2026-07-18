# Specter AI Coding Standards

This document establishes the guidelines and quality bar for any code entering the Specter AI repositories.

---

## 1. General Principles

*   **No Placeholders**: Do not check-in stub files containing comments like `// TODO: Implement later` unless accompanied by a tracking issue.
*   **Type Safety**: TypeScript must be configured in `strict` mode. Avoid the use of `any` types; prefer strict schemas, unions, and interfaces.
*   **Keep Code Flat**: Avoid deep nesting. Prefer early returns and guard clauses.

---

## 2. Formatting & Styles

*   **Prettier**: Standard configuration is applied workspace-wide. Indents are 2 spaces, double quotes are avoided where possible in favor of single quotes.
*   **ESLint**: Configured to flag unused imports, implicit globals, and loose equality.

---

## 3. Error Handling

*   **Never swallow errors**: Catch blocks must either log the complete trace, propagate it up, or transform it into a typed outcome wrapper.
*   **Express Routes**: Wrap async handlers in error-handler middleware to prevent unhandled promise rejections from crashing the kernel process.
