**Dispatch queue:**
- Row 1: [BLR-1042]
- Row 2: [BLR-1042]. This is a redelivery of P-903, so it is ignored.
- Row 3: [BLR-1042, BLR-1043]

**Shipment identifier: `order_id`.** Policy says one prepaid order ships in one parcel. `buyer` can't define it, because Asha's two paid orders must ship separately. `delivery` changes when a notification is resent, so it would duplicate parcels. `payment_id` only detects repeated notifications.