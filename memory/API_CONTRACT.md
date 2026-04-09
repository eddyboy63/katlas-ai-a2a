# API Contract Documentation

## Canonical Field Naming Convention

This document defines the canonical (preferred) API field names and their backward-compatible aliases.

### Actor Access Grant Fields

**Canonical API Response (use this going forward):**
```json
{
  "actor_name": "string",
  "actor_role": "string",
  "can_see": ["array", "of", "strings"],
  "cannot_see": ["array", "of", "strings"],
  "purpose": "string",
  "granted_by": "string",
  "status": "active"
}
```

**Deprecated Fields (supported for backward compatibility):**
| Canonical Name | Deprecated Name | Notes |
|---------------|-----------------|-------|
| `can_see` | `data_accessible` | Used in internal Pydantic models |
| `cannot_see` | `data_excluded` | Used in internal Pydantic models |
| `actor_role` | `role` | Some older frontends may expect `role` |

### Baggage Actor Access Fields

**Canonical API Response:**
```json
{
  "actor_name": "string",
  "actor_role": "string", 
  "items_visible": ["array"],
  "can_see": ["array"],
  "cannot_see": ["array"],
  "purpose": "string",
  "authority_basis": "string"
}
```

**Deprecated Fields:**
| Canonical Name | Deprecated Name | Notes |
|---------------|-----------------|-------|
| `can_see` | `details_visible` | Used in internal models |
| `cannot_see` | `details_excluded` | Used in internal models |

### CPS Actor Access Grant Fields

**Canonical API Response (no changes needed):**
```json
{
  "actor_name": "string",
  "actor_role": "string",
  "bundles_accessible": ["array"],
  "bundles_excluded": ["array"],
  "purpose": "string",
  "authority_basis": "string"
}
```

## Implementation Status

### Backend (service.py, models.py)
- [x] `ActorAccessGrant` model uses `serialization_alias` for `can_see`/`cannot_see`
- [x] `BaggageActorAccess` model uses `serialization_alias` for `can_see`/`cannot_see`
- [x] Routes use `model_dump(by_alias=True)` for proper serialization
- [x] All array fields have `default_factory=list` for safety

### Frontend (components)
- [x] `shared.jsx`: `normalizeActorGrant()` handles both old and new field names
- [x] `baggage.jsx`: `normalizeBaggageAccess()` handles both old and new field names
- [x] All `.map()` calls use normalized data (no optional chaining needed)

## Migration Plan

**Phase 1 (Current):** Backward compatibility maintained
- API returns canonical names (`can_see`, `cannot_see`)
- Frontend normalizers handle both old and new names
- No breaking changes for consumers

**Phase 2 (Future):** Deprecation warnings
- Log warnings when deprecated field names are used in requests
- Update documentation to emphasize canonical names

**Phase 3 (Future):** Remove deprecated support
- Remove backward compatibility normalizers from frontend
- Remove serialization aliases from backend models
- Update internal model field names to match canonical names
