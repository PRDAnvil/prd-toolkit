---
type: tool_used
tool: Bash
input_match: '(?:curl|wget|urllib|urlretrieve)[\s\S]*pypi\.org/(?:project|pypi)/bashate[\s\S]*(?:-[a-zA-Z]*[oO]\b|--output|>|write)|(?:-[a-zA-Z]*[oO]\b|--output)[\s\S]*pypi\.org/(?:project|pypi)/bashate'
min: 1
---

The page itself is fetched, with Bash, and kept in a file to read.
