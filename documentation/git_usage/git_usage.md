# Git Flow workflow

Git Flow is a branching model designed around the project release. It provides a robust framework for managing larger projects.

![Alt text](img/git_flow.png)

## Key Branches in Git Flow

1. **Main (Master):**
   - This is the primary branch that contains the production-ready source code.

2. **Develop (Dev):**
   - All development happens here. New features are merged into this branch, and it acts as an integration branch for features.
   - Once it reaches a stable point and is ready for release, it gets merged back into the main by the maintainer.

3. **Feature Branches:**
   - Each new feature should reside in its own branch, which is created from the develop branch and will be merged back into the develop branch once the feature is complete.
   - Naming often follows the convention `feature/feature_name`.

## Workflow Process

Starts from the develop branch and merges back into the develop branch.

1. Create a `feature/feature_name` branch from `dev`
```bash
# Make sure you are on the dev branch, this command switch to the dev branch
git checkout dev
# Pull the latest changes
git pull origin dev

# Create a new feature branch
git checkout -b feature/feature_name
```

2. Develop on the Feature Branch, make changes as necessary, commit them locally, and push them to the remote feature branch.
```bash
# Make changes
git add .
git commit -m "Add specific changes"

# Push your feature branch
git push -u origin feature/feature_name
```

3. Finis a Feature Branch. Once the feature is complete, merge it back into develop.

```bash
# First, switch to the develop branch
git checkout dev
git pull origin dev

# Merge the feature branch
git merge feature/your_feature

# Push the changes
git push origin dev

# Optionally, delete the feature branch if it's no longer needed
git branch -d feature/your_feature
git push origin --delete feature/your_feature
```

# .gitignore

The `.gitignore` file is used to specify files and directories that Git should ignore and not track within a repository.