from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models import (
    DisasterEvent,
    EmergencyRequest,
    InventoryItem,
    InventoryTransaction,
    Notification,
    RoadClosure,
    Role,
    User,
    Vehicle,
    VehicleHistory,
    Warehouse,
)

SUPPLY_CATALOG = [
    ("food_packages", "Emergency Food Rations", "packs", 180),
    ("drinking_water", "Potable Water Cases (12L)", "cases", 220),
    ("medicines", "Essential Trauma & Rx Kits", "kits", 90),
    ("first_aid_kits", "Field First Aid Kits", "kits", 110),
    ("blankets", "Thermal Relief Blankets", "units", 140),
    ("hygiene_kits", "Sanitation & Hygiene Kits", "kits", 130),
]


def seed_database(db: Session) -> None:
    """Idempotently populate roles, initial users, warehouses, supplies, fleet, and baseline events."""
    if db.query(Role).count() == 0:
        roles = [
            Role(name="admin", description="Full command, configuration, user role & approval authority"),
            Role(name="coordinator", description="Operations coordinator with dispatch & simulation approval"),
            Role(name="viewer", description="Read-only situational awareness & analytics observer"),
        ]
        db.add_all(roles)
        db.flush()

    role_map = {r.name: r for r in db.query(Role).all()}

    if db.query(User).count() == 0:
        users = [
            User(
                email="admin@resq.ai",
                full_name="Command Director",
                hashed_password=hash_password("ResqAdmin!2026"),
                role_id=role_map["admin"].id,
                is_active=True,
            ),
            User(
                email="operator@resq.ai",
                full_name="Field Coordinator",
                hashed_password=hash_password("ResqOps!2026"),
                role_id=role_map["coordinator"].id,
                is_active=True,
            ),
            User(
                email="viewer@resq.ai",
                full_name="Situation Analyst",
                hashed_password=hash_password("ResqView!2026"),
                role_id=role_map["viewer"].id,
                is_active=True,
            ),
        ]
        db.add_all(users)
        db.flush()

    if db.query(Warehouse).count() == 0:
        warehouses = [
            Warehouse(
                code="WH-NORTH-01",
                name="Chennai North Relief Hub",
                location_name="Ennore Logistics Park, Chennai",
                latitude=13.2105,
                longitude=80.3203,
                storage_capacity=25000,
                contact_name="Arjun Nair",
                contact_phone="+91-44-5550-0111",
                contact_email="north.hub@resq.ai",
                operational_status="operational",
            ),
            Warehouse(
                code="WH-CENTRAL-02",
                name="Guindy Central Medical Depot",
                location_name="Guindy Industrial Estate, Chennai",
                latitude=13.0068,
                longitude=80.2206,
                storage_capacity=18000,
                contact_name="Meera Krishnan",
                contact_phone="+91-44-5550-0222",
                contact_email="central.depot@resq.ai",
                operational_status="operational",
            ),
            Warehouse(
                code="WH-SOUTH-03",
                name="Tambaram Southern Staging Base",
                location_name="Tambaram Bypass, Chennai",
                latitude=12.9249,
                longitude=80.1000,
                storage_capacity=22000,
                contact_name="Vikram Rao",
                contact_phone="+91-44-5550-0333",
                contact_email="south.base@resq.ai",
                operational_status="operational",
            ),
            Warehouse(
                code="WH-WEST-04",
                name="Sriperumbudur Inland Reserve",
                location_name="NH-48 Corridor, Sriperumbudur",
                latitude=12.9675,
                longitude=79.9419,
                storage_capacity=30000,
                contact_name="Kavitha Menon",
                contact_phone="+91-44-5550-0444",
                contact_email="west.reserve@resq.ai",
                operational_status="operational",
            ),
        ]
        db.add_all(warehouses)
        db.flush()

        stock_matrix = {
            "WH-NORTH-01": {
                "food_packages": 1400,
                "drinking_water": 2100,
                "medicines": 420,
                "first_aid_kits": 650,
                "blankets": 900,
                "hygiene_kits": 780,
            },
            "WH-CENTRAL-02": {
                "food_packages": 850,
                "drinking_water": 1100,
                "medicines": 960,
                "first_aid_kits": 1200,
                "blankets": 540,
                "hygiene_kits": 620,
            },
            "WH-SOUTH-03": {
                "food_packages": 1650,
                "drinking_water": 1950,
                "medicines": 310,
                "first_aid_kits": 490,
                "blankets": 1150,
                "hygiene_kits": 890,
            },
            "WH-WEST-04": {
                "food_packages": 2200,
                "drinking_water": 2600,
                "medicines": 520,
                "first_aid_kits": 740,
                "blankets": 1500,
                "hygiene_kits": 1100,
            },
        }

        for wh in warehouses:
            for category, item_name, unit, threshold in SUPPLY_CATALOG:
                qty = stock_matrix[wh.code][category]
                item = InventoryItem(
                    warehouse_id=wh.id,
                    category=category,
                    item_name=item_name,
                    unit=unit,
                    stock_quantity=qty,
                    reserved_quantity=0,
                    reorder_threshold=threshold,
                )
                db.add(item)
                db.flush()
                db.add(
                    InventoryTransaction(
                        inventory_item_id=item.id,
                        warehouse_id=wh.id,
                        transaction_type="restock",
                        quantity_delta=qty,
                        balance_after=qty,
                        reference_type="seed",
                        notes=f"Initial verified inventory baseline for {wh.code}",
                    )
                )

    wh_by_code = {w.code: w for w in db.query(Warehouse).all()}

    if db.query(Vehicle).count() == 0:
        vehicles = [
            Vehicle(
                vehicle_code="VEH-TRK-01",
                name="Heavy Relief Hauler Alpha",
                vehicle_type="cargo_truck",
                capacity_units=1800,
                current_location=wh_by_code["WH-NORTH-01"].location_name,
                latitude=wh_by_code["WH-NORTH-01"].latitude,
                longitude=wh_by_code["WH-NORTH-01"].longitude,
                availability_status="available",
                assigned_warehouse_id=wh_by_code["WH-NORTH-01"].id,
                delivery_status="idle",
            ),
            Vehicle(
                vehicle_code="VEH-WTR-02",
                name="AquaTanker Rapid-2",
                vehicle_type="water_tanker",
                capacity_units=2200,
                current_location=wh_by_code["WH-NORTH-01"].location_name,
                latitude=wh_by_code["WH-NORTH-01"].latitude,
                longitude=wh_by_code["WH-NORTH-01"].longitude,
                availability_status="available",
                assigned_warehouse_id=wh_by_code["WH-NORTH-01"].id,
                delivery_status="idle",
            ),
            Vehicle(
                vehicle_code="VEH-MED-03",
                name="Mobile Trauma Unit M1",
                vehicle_type="medical_unit",
                capacity_units=950,
                current_location=wh_by_code["WH-CENTRAL-02"].location_name,
                latitude=wh_by_code["WH-CENTRAL-02"].latitude,
                longitude=wh_by_code["WH-CENTRAL-02"].longitude,
                availability_status="available",
                assigned_warehouse_id=wh_by_code["WH-CENTRAL-02"].id,
                delivery_status="idle",
            ),
            Vehicle(
                vehicle_code="VEH-VAN-04",
                name="Swift Rescue Van R4",
                vehicle_type="rescue_van",
                capacity_units=750,
                current_location=wh_by_code["WH-SOUTH-03"].location_name,
                latitude=wh_by_code["WH-SOUTH-03"].latitude,
                longitude=wh_by_code["WH-SOUTH-03"].longitude,
                availability_status="available",
                assigned_warehouse_id=wh_by_code["WH-SOUTH-03"].id,
                delivery_status="idle",
            ),
            Vehicle(
                vehicle_code="VEH-TRK-05",
                name="Southern Supply Convoy S5",
                vehicle_type="cargo_truck",
                capacity_units=2400,
                current_location=wh_by_code["WH-SOUTH-03"].location_name,
                latitude=wh_by_code["WH-SOUTH-03"].latitude,
                longitude=wh_by_code["WH-SOUTH-03"].longitude,
                availability_status="available",
                assigned_warehouse_id=wh_by_code["WH-SOUTH-03"].id,
                delivery_status="idle",
            ),
            Vehicle(
                vehicle_code="VEH-TRK-06",
                name="Inland Corridor Carrier W6",
                vehicle_type="cargo_truck",
                capacity_units=3000,
                current_location=wh_by_code["WH-WEST-04"].location_name,
                latitude=wh_by_code["WH-WEST-04"].latitude,
                longitude=wh_by_code["WH-WEST-04"].longitude,
                availability_status="available",
                assigned_warehouse_id=wh_by_code["WH-WEST-04"].id,
                delivery_status="idle",
            ),
            Vehicle(
                vehicle_code="VEH-BOT-07",
                name="Amphibious Flood Boat B7",
                vehicle_type="boat",
                capacity_units=650,
                current_location=wh_by_code["WH-CENTRAL-02"].location_name,
                latitude=wh_by_code["WH-CENTRAL-02"].latitude,
                longitude=wh_by_code["WH-CENTRAL-02"].longitude,
                availability_status="available",
                assigned_warehouse_id=wh_by_code["WH-CENTRAL-02"].id,
                delivery_status="idle",
            ),
            Vehicle(
                vehicle_code="VEH-HEL-08",
                name="AirLift MedEvac Chopper H8",
                vehicle_type="helicopter",
                capacity_units=1100,
                current_location=wh_by_code["WH-WEST-04"].location_name,
                latitude=wh_by_code["WH-WEST-04"].latitude,
                longitude=wh_by_code["WH-WEST-04"].longitude,
                availability_status="available",
                assigned_warehouse_id=wh_by_code["WH-WEST-04"].id,
                delivery_status="idle",
            ),
        ]
        db.add_all(vehicles)
        db.flush()
        for v in vehicles:
            db.add(
                VehicleHistory(
                    vehicle_id=v.id,
                    status=v.availability_status,
                    location_name=v.current_location,
                    latitude=v.latitude,
                    longitude=v.longitude,
                    notes="Vehicle stationed at home warehouse",
                )
            )

    if db.query(DisasterEvent).count() == 0:
        event = DisasterEvent(
            title="Northeast Monsoon Coastal Surge Watch",
            category="heavy_rainfall",
            severity="high",
            epicenter_lat=13.0827,
            epicenter_lon=80.2707,
            radius_km=30.0,
            status="active",
            is_simulated=False,
            metadata_json={"rainfall_mm_hr": 42, "wind_kph": 54, "source": "Configured Baseline"},
        )
        db.add(event)
        db.flush()

        emergencies = [
            EmergencyRequest(
                request_code="EMR-1001",
                title="Velachery Low-Lying Ward Waterlogging",
                disaster_category="flood",
                disaster_event_id=event.id,
                location_name="Velachery, South Chennai",
                latitude=12.9815,
                longitude=80.2180,
                affected_people=480,
                food_required=320,
                water_required=450,
                medicine_required=120,
                description="Standing floodwater along inner arterial streets requiring potable water, rations, and pediatric/trauma medical kits.",
                status="open",
                priority="critical",
                ai_rationale="Pending multi-agent evaluation.",
                is_simulated=False,
            ),
            EmergencyRequest(
                request_code="EMR-1002",
                title="Royapuram Fishing Harbor Shelter Support",
                disaster_category="cyclone",
                disaster_event_id=event.id,
                location_name="Royapuram, North Chennai",
                latitude=13.1143,
                longitude=80.2932,
                affected_people=260,
                food_required=220,
                water_required=260,
                medicine_required=80,
                description="Coastal shelter housing displaced families needing dry rations, clean drinking water, and blankets.",
                status="open",
                priority="high",
                ai_rationale="Pending multi-agent evaluation.",
                is_simulated=False,
            ),
            EmergencyRequest(
                request_code="EMR-1003",
                title="Mudichur Relief Camp Supply Request",
                disaster_category="heavy_rainfall",
                disaster_event_id=event.id,
                location_name="Mudichur, Tambaram West",
                latitude=12.9125,
                longitude=80.0715,
                affected_people=190,
                food_required=160,
                water_required=200,
                medicine_required=60,
                description="Community school shelter requesting replenishment of drinking water and hygiene kits.",
                status="open",
                priority="medium",
                ai_rationale="Pending multi-agent evaluation.",
                is_simulated=False,
            ),
        ]
        db.add_all(emergencies)

    if db.query(RoadClosure).count() == 0:
        db.add_all(
            [
                RoadClosure(
                    name="Adyar Causeway Submersion Zone",
                    latitude=13.0110,
                    longitude=80.2565,
                    radius_km=1.8,
                    severity="blocked",
                    reason="Reported waterlogging above safe axle clearance",
                    is_active=True,
                    is_simulated=False,
                ),
                RoadClosure(
                    name="Ennore Creek Bridge Structural Check",
                    latitude=13.2190,
                    longitude=80.3280,
                    radius_km=1.2,
                    severity="restricted",
                    reason="Heavy commercial weight restriction during surge",
                    is_active=True,
                    is_simulated=False,
                ),
            ]
        )

    if db.query(Notification).count() == 0:
        db.add_all(
            [
                Notification(
                    title="Command Center Initialized",
                    message="4 regional warehouses, 8 fleet vehicles, and 3 active emergency requests loaded into operational database.",
                    severity="info",
                    category="system",
                    link_path="/app/overview",
                ),
                Notification(
                    title="Weather Threshold Watch",
                    message="Heavy rainfall band (42 mm/hr) monitored over Chennai coastal sector. Run Weather Intelligence for live advisory.",
                    severity="warning",
                    category="weather",
                    link_path="/app/agents",
                ),
            ]
        )

    db.commit()
