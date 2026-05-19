# Data model

## Vocabulary sheet (worksheet 0)

| Column | Description |
|--------|-------------|
| Student Name | Student identifier |
| Lesson | Lesson number |
| Word | Hebrew word |
| Transliteration | English phonetics |
| Translation/Definition | Meaning |
| Usage Example | Hebrew sentence + `EN:` translation |
| Verb Conjugations | Optional: `Present: … \| Past: … \| Future: …` |

## StudentProgress sheet

| Column | Description |
|--------|-------------|
| Student Name | |
| Lesson | |
| Word | |
| Status | `known` \| `half` \| `review` |
| Updated At | ISO timestamp |

## Backend

Set in `.streamlit/secrets.toml`:

```toml
[backend]
type = "sheets"   # default
# type = "local"  # JSON in data/store/
```

Code uses `portal.data.get_repository()` — swap backends without changing UI.
