"""
Remove duplicate approve/reject/verify endpoints from admin_routes.py
Keep only the 3 unified endpoints at the end
"""

from pathlib import Path
import re

# Read the file
admin_routes = Path("app/routers/admin_routes.py")
content = admin_routes.read_text(encoding="utf-8")
lines = content.split("\n")

print(f"📊 Original file: {len(lines)} lines")

# Endpoints to remove (line numbers from grep search - 1 for 0-based indexing)
# Format: (start_line, endpoint_pattern)
DUPLICATES_TO_REMOVE = [
    # Debug endpoint
    (283, "/debug/approve-test"),
    # Verify agri-copilot (old location)
    (1114, "/verify/agri-copilot"),
    # Old approve/reject/verify patterns
    (3087, "/approve/farmer"),
    (3131, "/approve/vendor"),
    (3175, "/approve/buyer"),
    (3219, "/reject/farmer"),
    (3261, "/reject/vendor"),
    (3303, "/reject/buyer"),
    (3345, "/reject/landowner"),
    (3451, "/verify/farmer"),
    (3515, "/verify/landowner"),
    (3563, "/verify/vendor"),
    (3602, "/verify/buyer"),
    (3641, "/verify-user"),
    (3696, "/approve-agri-copilot"),
    (3772, "/reject-agri-copilot"),
    (4021, "/reject-agri-copilot"),  # duplicate
    # New style paths
    (4449, "/farmer/{farmer_id}/approve"),
    (4482, "/farmer/{farmer_id}/reject"),
    (4517, "/buyer/{buyer_id}/approve"),
    (4550, "/buyer/{buyer_id}/reject"),
    (4585, "/vendor/{vendor_id}/approve"),
    (4618, "/vendor/{vendor_id}/reject"),
    (4653, "/landowner/{landowner_id}/approve"),
    (4686, "/landowner/{landowner_id}/reject"),
    (4721, "/agri-copilot/{copilot_id}/approve"),
    (4754, "/agri-copilot/{copilot_id}/reject"),
    (4789, "/reject-user"),
]

print(f"\n🎯 Endpoints to remove: {len(DUPLICATES_TO_REMOVE)}")

# Function to find the end of a function (next @router or end of file)
def find_function_end(lines, start_line):
    """Find where the function ends (next @router decorator or end of file)"""
    for i in range(start_line + 1, len(lines)):
        line = lines[i].strip()
        if line.startswith("@router."):
            return i - 1
        # Also stop at class definitions or major section comments
        if line.startswith("class ") or (line.startswith("#") and "=" * 10 in line):
            return i - 1
    return len(lines) - 1

# Collect line ranges to remove
ranges_to_remove = []
for start_line, pattern in DUPLICATES_TO_REMOVE:
    end_line = find_function_end(lines, start_line)
    ranges_to_remove.append((start_line, end_line, pattern))
    print(f"  Lines {start_line:5d}-{end_line:5d}: {pattern}")

# Sort ranges in reverse order (remove from bottom to top to maintain line numbers)
ranges_to_remove.sort(reverse=True)

print(f"\n🔧 Removing {len(ranges_to_remove)} duplicate endpoints...")

# Remove the ranges
new_lines = lines.copy()
total_removed = 0
for start, end, pattern in ranges_to_remove:
    # Keep a marker comment
    marker = f"\n# 🗑️ Removed duplicate: {pattern}\n"
    del new_lines[start:end+1]
    new_lines.insert(start, marker)
    removed_count = end - start + 1
    total_removed += removed_count
    print(f"  ✅ Removed {removed_count:4d} lines: {pattern}")

print(f"\n📊 New file: {len(new_lines)} lines")
print(f"📉 Removed: {total_removed} lines")
print(f"📈 Saved: {len(lines) - len(new_lines)} lines")

# Write the new file
new_content = "\n".join(new_lines)
backup_path = admin_routes.with_suffix(".py.backup")
admin_routes.rename(backup_path)
print(f"\n💾 Backup saved: {backup_path}")

admin_routes.write_text(new_content, encoding="utf-8")
print(f"✅ Updated: {admin_routes}")

# Count remaining endpoints
remaining_post = new_content.count("@router.post")
remaining_get = new_content.count("@router.get")
remaining_put = new_content.count("@router.put")
remaining_delete = new_content.count("@router.delete")
total_remaining = remaining_post + remaining_get + remaining_put + remaining_delete

print(f"\n📊 Endpoint count after removal:")
print(f"   POST:   {remaining_post}")
print(f"   GET:    {remaining_get}")
print(f"   PUT:    {remaining_put}")
print(f"   DELETE: {remaining_delete}")
print(f"   TOTAL:  {total_remaining}")
print(f"\n🎉 Reduced from 87 → {total_remaining} endpoints!")
