"""
Add this to storage_guard.py router after vendor_confirm endpoint (around line 1120)
"""

# ============================================================================
# TRANSPORT TRACKING & STATUS UPDATES
# ============================================================================

class UpdateTransportStatusRequest(BaseModel):
    """Request to update transport booking status"""
    status: str  # CONFIRMED, IN_TRANSIT, DELIVERED, CANCELLED
    notes: Optional[str] = None


@storage_guard_router.post("/transport/{transport_id}/status")
def update_transport_status(
    transport_id: UUID,
    vendor_id: UUID,
    request: UpdateTransportStatusRequest,
    db: Session = Depends(get_db)
):
    """Update transport booking status (vendor only)"""
    try:
        transport = db.query(models.TransportBooking).filter(
            models.TransportBooking.id == transport_id
        ).first()
        
        if not transport:
            raise HTTPException(status_code=404, detail="Transport booking not found")
        
        # Verify vendor owns this transport
        if transport.vendor_id != vendor_id:
            raise HTTPException(status_code=403, detail="Not authorized to update this transport")
        
        # Validate status transition
        valid_statuses = ["CONFIRMED", "IN_TRANSIT", "DELIVERED", "CANCELLED"]
        if request.status.upper() not in valid_statuses:
            raise HTTPException(status_code=400, detail=f"Invalid status. Must be one of: {valid_statuses}")
        
        # Update status
        transport.booking_status = request.status.upper()
        if request.notes:
            transport.notes = request.notes
        transport.updated_at = datetime.now(timezone.utc)
        
        db.commit()
        db.refresh(transport)
        
        logger.info(f"✅ Transport {transport_id} status updated to {request.status}")
        
        return {
            "success": True,
            "message": f"Transport status updated to {request.status}",
            "transport": {
                "id": str(transport.id),
                "status": transport.booking_status,
                "updated_at": transport.updated_at.isoformat()
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating transport status: {e}")
        raise HTTPException(status_code=500, detail="Failed to update transport status")


@storage_guard_router.get("/transport/{transport_id}")
def get_transport_details(
    transport_id: UUID,
    db: Session = Depends(get_db)
):
    """Get complete transport booking details"""
    try:
        transport = db.query(models.TransportBooking).filter(
            models.TransportBooking.id == transport_id
        ).first()
        
        if not transport:
            raise HTTPException(status_code=404, detail="Transport not found")
        
        # Get vendor and vehicle details
        vendor_details = None
        if transport.vendor_id:
            vendor = db.query(models.Vendor).filter(models.Vendor.id == transport.vendor_id).first()
            if vendor:
                vendor_details = {
                    "id": str(vendor.id),
                    "name": vendor.vendor_name,
                    "phone": vendor.phone
                }
        
        return {
            "success": True,
            "transport": {
                "id": str(transport.id),
                "farmer_id": str(transport.farmer_id),
                "vendor_id": str(transport.vendor_id) if transport.vendor_id else None,
                "status": transport.booking_status,
                "payment_status": transport.payment_status,
                "pickup_location": transport.pickup_location,
                "pickup_lat": transport.pickup_lat,
                "pickup_lon": transport.pickup_lon,
                "delivery_location": transport.delivery_location,
                "delivery_lat": transport.delivery_lat,
                "delivery_lon": transport.delivery_lon,
                "pickup_date": transport.pickup_date.isoformat() if transport.pickup_date else None,
                "estimated_delivery_date": transport.estimated_delivery_date.isoformat() if transport.estimated_delivery_date else None,
                "actual_delivery_date": transport.actual_delivery_date.isoformat() if transport.actual_delivery_date else None,
                "cargo_type": transport.crop_type,
                "quantity_kg": transport.quantity_kg,
                "distance_km": transport.distance_km,
                "total_price": float(transport.total_price) if transport.total_price else 0,
                "created_at": transport.created_at.isoformat() if transport.created_at else None,
                "updated_at": transport.updated_at.isoformat() if transport.updated_at else None,
                "vendor": vendor_details
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching transport details: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch transport details")
