import asyncio
import random


async def check_availability(service_type: str, date: str) -> dict[str, object]:
    """Simulate checking if a service is available (80% success rate)."""

    await asyncio.sleep(0.3)

    if random.random() < 0.2:
        return {
            "success": False,
            "message": f"{service_type} is not available on {date}.",
        }

    return {
        "success": True,
        "message": f"{service_type} is available on {date}.",
    }


async def book_service(service_type: str, details: str) -> dict[str, object]:
    """Simulate booking any service (85% success rate)."""

    await asyncio.sleep(0.5)

    if random.random() < 0.15:
        return {
            "success": False,
            "message": f"Failed to book {service_type}: {details}.",
        }

    booking_id = f"BK-{random.randint(1000, 9999)}"
    return {
        "success": True,
        "message": f"{service_type} booked successfully. Booking ID: {booking_id}.",
        "booking_id": booking_id,
    }


async def cancel_booking(booking_id: str) -> dict[str, object]:
    """Simulate cancelling any booking (80% success rate)."""

    await asyncio.sleep(0.5)

    if random.random() < 0.2:
        return {
            "success": False,
            "message": f"Failed to cancel booking {booking_id}. Please try again.",
        }

    return {
        "success": True,
        "message": f"Booking {booking_id} cancelled successfully.",
    }


async def process_refund(booking_id: str, amount: float) -> dict[str, object]:
    """Simulate processing a refund (100% success rate)."""

    await asyncio.sleep(0.8)

    return {
        "success": True,
        "message": f"Refund of ${amount:.2f} processed for booking {booking_id}.",
    }


async def send_notification(channel: str, recipient: str, message: str) -> dict[str, object]:
    """Simulate sending a notification (100% success rate)."""

    await asyncio.sleep(1)

    return {
        "success": True,
        "message": f"Notification sent via {channel} to {recipient}: {message}",
    }
