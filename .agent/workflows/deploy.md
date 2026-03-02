---
description: Deploy changes to Streamlit Cloud (via GitHub)
---
1. Check git status to see modified files
   `git status`

2. Add all changes to staging
   `git add .`

// turbo
3. Commit the changes with a timestamped message
   `git commit -m "Update application content"`

// turbo
4. Push changes to GitHub (triggers Streamlit auto-redeploy)
   `git push`
