## 2027-01-01 20:04 - The release steps check removed words before the branch is cut

**Reasoning:** The check adds up every cut since the last release, so it asks for rows that no single pull request needed. Found only on the promote branch, that means a new pull request into dev and a new branch.

**Alternatives considered:** Have the check add up the rows since the base: more code for something that happens once a release

**Implications:**
- 4 skills get 1 row each for this release, and each adds up rows that were already reviewed

---

