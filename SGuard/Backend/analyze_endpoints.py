"""
Add deprecation warnings to old endpoints before removal
This ensures anyone using them gets a clear migration message
"""

from pathlib import Path

# Read the admin_routes.py file
admin_routes_path = Path("app/routers/admin_routes.py")
content = admin_routes_path.read_text(encoding="utf-8")
lines = content.split("\n")

# Endpoints to deprecate
DEPRECATION_MESSAGE = '''    """
    ⚠️ DEPRECATED: This endpoint is deprecated and will be removed soon.
    
    Please use the unified endpoint instead:
    POST /admin/users/{user_type}/{user_id}/approve
    
    Example: POST /admin/users/farmer/{{farmer_id}}/approve
    """
    import warnings
    warnings.warn("This endpoint is deprecated. Use POST /admin/users/{user_type}/{user_id}/approve instead", DeprecationWarning)
'''

# For now, let's just count how many we need to remove
approve_count = content.count("@router.post") - 3  # -3 for unified ones

print(f"📊 Total POST endpoints: {content.count('@router.post')}")
print(f"📊 Unified endpoints: 3")
print(f"📊 Remaining: {content.count('@router.post') - 3}")
