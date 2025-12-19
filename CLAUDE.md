# Project Overview

This project follows a structured development workflow with clear documentation and incremental progress tracking.

## Core Workflow Documents

The project maintains three critical documents that guide all development work:

- **PRD.md** (Product Requirements Document): Defines what we're building and why
- **TRD.md** (Technical Requirements Document): Specifies how we're building it
- **TODO.md**: Lists tasks in priority order

**CRITICAL**: Always read these documents before starting any work. Follow TODO.md order unless explicitly instructed otherwise.

## Documentation Update Protocol

After completing any significant work:

1. Update TODO.md to reflect completed tasks
2. Update TRD.md if technical implementation details changed
3. Update PRD.md if feature scope or requirements evolved

Never skip documentation updates - they maintain project continuity across sessions.

## User Consultation Workflow

When user input is needed for decisions:

1. Write clear, specific questions in `REQUEST.md`
2. Format: `Q. [Your specific question with context]`
3. User will respond with: `A. [Their answer]`
4. Read REQUEST.md at start of next session to incorporate answers
5. Archive resolved Q&A pairs in REQUEST.md (mark as resolved or move to bottom)

**Example:**
```markdown
## Pending Questions

Q. Should the video encoding use H.265 or H.264? H.265 provides better compression but requires more CPU. Current workflow uses H.264.

## Resolved

Q. Should API calls be batched?
A. Yes, batch in groups of 50 to stay under rate limits.
```

## Work Efficiency Guidelines

### API Usage Optimization

- Break work into logical, complete units (single feature, single component)
- Avoid excessive context switching between unrelated tasks
- Complete, test, and document one unit before moving to next
- Use `/clear` when starting genuinely new work to free up context

### Incremental Progress

- Aim for working code at each step, not perfect code
- Commit frequently with descriptive messages
- Each work unit should be independently testable
- Document assumptions and trade-offs in code comments when relevant

## Technology Context

### Primary Languages
- Python (main scripting language)
- Golang (in documents)
- graphQL (in documents)

### Development Environment
- Windows 11 PC
- Ubuntu NAS server ("Efirlus-NAS")
- Multilingual content (Korean, Japanese, Chinese, English)

## Best Practices

### Before Starting Work
1. Read PRD.md, TRD.md, and TODO.md
2. Check REQUEST.md for any pending answers
3. Understand the current task's scope and dependencies
4. Ask questions in REQUEST.md if requirements are unclear

### During Work
- Follow existing code style and patterns
- Write clear commit messages explaining *what* and *why*
- Test changes in isolation before integration
- Keep changes focused on current task

### After Completing Work
- Update all three core documents
- Write new questions in REQUEST.md if needed
- Verify code runs without errors
- Document any known limitations or future considerations

## Communication Style

- Be direct and concise
- Provide context for technical decisions
- Surface problems early via REQUEST.md
- Explain trade-offs when multiple approaches exist
- Don't over-explain well-established concepts
- Speak Korean

## Quality Standards

- Code should be production-ready, not prototype quality
- Error handling for expected failure cases
- Clear variable and function names
- Sufficient logging for debugging
- No hardcoded credentials or sensitive data

## Remember

This workflow exists to maintain clarity and continuity. When in doubt:
- Check the documents first
- Ask in REQUEST.md rather than assume
- Document your work immediately after completing it
- Work in focused, testable increments