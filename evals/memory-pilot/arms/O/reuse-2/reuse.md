# Reuse

### R7 Slug helper exists
Keywords: slug, url, segment, lowercase, hyphen, punctuation, display name, normalize
Paths: shop/platform/content/naming/handles.py
A helper `make_handle` already lowercases, folds accents to base letters, collapses punctuation and whitespace runs to one hyphen, and trims edge hyphens.
Rule: do not write a second slug regex.
