"""
Script to identify and mark duplicate endpoints for removal
"""

# Duplicate endpoints to remove (keeping line numbers for reference)
DUPLICATES_TO_REMOVE = [
    # Approve endpoints (10 duplicates)
    {"start": 3019, "pattern": "/approve/landowner/{landowner_id}"},
    {"start": 3063, "pattern": "/approve/farmer/{farmer_id}"},
    {"start": 3107, "pattern": "/approve/vendor/{vendor_id}"},
    {"start": 3151, "pattern": "/approve/buyer/{buyer_id}"},
    {"start": 3672, "pattern": "/approve-agri-copilot/{copilot_id}"},
    {"start": 4425, "pattern": "/farmer/{farmer_id}/approve"},
    {"start": 4493, "pattern": "/buyer/{buyer_id}/approve"},
    {"start": 4561, "pattern": "/vendor/{vendor_id}/approve"},
    {"start": 4629, "pattern": "/landowner/{landowner_id}/approve"},
    {"start": 4697, "pattern": "/agri-copilot/{copilot_id}/approve"},
    
    # Reject endpoints (11 duplicates - includes 2 agri-copilot variants)
    {"start": 3195, "pattern": "/reject/farmer/{farmer_id}"},
    {"start": 3237, "pattern": "/reject/vendor/{vendor_id}"},
    {"start": 3279, "pattern": "/reject/buyer/{buyer_id}"},
    {"start": 3321, "pattern": "/reject/landowner/{landowner_id}"},
    {"start": 3748, "pattern": "/reject-agri-copilot/{copilot_id}"},
    {"start": 3997, "pattern": "/reject-agri-copilot/{copilot_id}"},  # duplicate
    {"start": 4458, "pattern": "/farmer/{farmer_id}/reject"},
    {"start": 4526, "pattern": "/buyer/{buyer_id}/reject"},
    {"start": 4594, "pattern": "/vendor/{vendor_id}/reject"},
    {"start": 4662, "pattern": "/landowner/{landowner_id}/reject"},
    {"start": 4730, "pattern": "/agri-copilot/{copilot_id}/reject"},
    
    # Verify endpoints (6 duplicates)
    {"start": 1115, "pattern": "/verify/agri-copilot/{copilot_id}"},
    {"start": 3427, "pattern": "/verify/farmer/{farmer_id}"},
    {"start": 3491, "pattern": "/verify/landowner/{landowner_id}"},
    {"start": 3539, "pattern": "/verify/vendor/{vendor_id}"},
    {"start": 3578, "pattern": "/verify/buyer/{buyer_id}"},
    
    # Generic verify/reject user (2 duplicates)
    {"start": 3617, "pattern": "/verify-user/{user_id}"},
    {"start": 4765, "pattern": "/reject-user/{user_id}"},
    
    # Debug endpoint (1 to remove)
    {"start": 284, "pattern": "/debug/approve-test/{copilot_id}"},
]

print(f"📊 Total duplicate endpoints to remove: {len(DUPLICATES_TO_REMOVE)}")
print(f"\n✅ Keep these unified endpoints:")
print(f"   - POST /users/{{user_type}}/{{user_id}}/approve (line ~5169)")
print(f"   - POST /users/{{user_type}}/{{user_id}}/reject (line ~5205)")
print(f"   - POST /users/{{user_type}}/{{user_id}}/verify (line ~5237)")
print(f"\n🎯 Removing 30 duplicates will take us from 87 → 57 endpoints")
print(f"   (Still need to add document GET/PUT and bulk-upload unified endpoints)")
