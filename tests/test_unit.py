import pytest

from pydantic import ValidationError
from src.models import Apartment, Tenant


def test_apartment_fields():
    data = Apartment(
        key="apart-test",
        name="Test Apartment",
        location="Test Location",
        area_m2=50.0,
        rooms={
            "room-1": {"name": "Living Room", "area_m2": 30.0},
            "room-2": {"name": "Bedroom", "area_m2": 20.0}
        }
    )
    assert data.key == "apart-test"
    assert data.name == "Test Apartment"
    assert data.location == "Test Location"
    assert data.area_m2 == 50.0
    assert len(data.rooms) == 2


def test_apartment_from_dict():
    data = {
        "key": "apart-test",
        "name": "Test Apartment",
        "location": "Test Location",
        "area_m2": 50.0,
        "rooms": {
            "room-1": {"name": "Living Room", "area_m2": 30.0},
            "room-2": {"name": "Bedroom", "area_m2": 20.0}
        }
    }
    apartment = Apartment(**data)
    assert apartment.key == data["key"]
    assert apartment.name == data["name"]
    assert apartment.location == data["location"]
    assert apartment.area_m2 == data["area_m2"]
    assert len(apartment.rooms) == len(data["rooms"])

    data['area_m2'] = "25m2" # Invalid field
    with pytest.raises(ValidationError):
        wrong_apartment = Apartment(**data)

def test_tenant_fields():
    tenant = Tenant(
        name='Test Tenant',
        apartment='apart-test',
        room='test-room',
        apartment_key='apart-test',
        rent_pln=1500.0,
        deposit_pln=3000.0,
        date_agreement_from='2024-01-01',
        date_agreement_to='2024-12-31'
    )

    assert tenant.name == 'Test Tenant'
    assert tenant.apartment == 'apart-test'
    assert tenant.room == 'test-room'
    assert tenant.apartment == 'apart-test'
    assert tenant.rent_pln == 1500.0
    assert tenant.deposit_pln == 3000.0
    assert tenant.date_agreement_from == '2024-01-01'
    assert tenant.date_agreement_to == '2024-12-31'

def test_tenant_from_dict():
    data = {
        "name": "Test Testowy",
        "apartment": "test-apart",
        "room": "test-room",
        "rent_pln": 4324.0,
        "deposit_pln": 12356.0,
        "date_agreement_from": "2032-01-01",
        "date_agreement_to": "2033-01-01"
    }
    tenant = Tenant(**data)
    assert tenant.name == data["name"]
    assert tenant.apartment == data["apartment"]
    assert tenant.room == data["room"]
    assert tenant.rent_pln == data["rent_pln"]

    with pytest.raises(ValidationError):
        data['rent_pln'] = "1500PLN" # Invalid field
        wrong_tenant = Tenant(**data)

import pytest
from src.manager import Manager

class DummyEvent:
    def __init__(self, apartment, solved):
        self.apartment = apartment
        self.solved = solved

@pytest.fixture
def manager_instance():
    manager = Manager.__new__(Manager)
    manager.apartments = {"apt_1": True}
    return manager

def test_generate_apartment_events_report_invalid_key(manager_instance):
    with pytest.raises(ValueError, match="Apartment key does not exist"):
        manager_instance.generate_apartment_events_report("invalid_key")

def test_generate_apartment_events_report_logic(manager_instance):
    event_1 = DummyEvent(apartment="apt_1", solved=False)
    event_2 = DummyEvent(apartment="apt_1", solved=True)
    event_3 = DummyEvent(apartment="apt_2", solved=False)
    
    manager_instance.apartment_events = [event_1, event_2, event_3]
    
    assert manager_instance.generate_apartment_events_report("apt_1") == [event_1]
    assert manager_instance.generate_apartment_events_report("apt_1", only_unsolved=False) == [event_1, event_2]

class DummySettlement:
    def __init__(self, month, apartment):
        self.month = month
        self.apartment = apartment

    def test_get_settlement_edge_cases(manager_instance):
        with pytest.raises(ValueError, match="Month must be between 1 and 12"):
            manager_instance.get_settlement("apt_1", 2023, 15)
        assert manager_instance.get_settlement("invalid_apt", 2023, 5) is None

    def test_create_tenants_settlements_edge_cases(manager_instance):
        bad_month_settlement = DummySettlement(month=15, apartment="apt_1")
        with pytest.raises(ValueError, match="Month must be between 1 and 12"):
            manager_instance.create_tenants_settlements(bad_month_settlement)
            
        bad_apt_settlement = DummySettlement(month=5, apartment="invalid_apt")
        assert manager_instance.create_tenants_settlements(bad_apt_settlement) is None

    def test_get_debtors_edge_cases(manager_instance):
        with pytest.raises(ValueError, match="Month must be between 1 and 12"):
            manager_instance.get_debtors("apt_1", 2023, 15)


def test_get_apartment_costs_edge_cases(manager_instance):
    with pytest.raises(ValueError, match="Month must be between 1 and 12"):
        manager_instance.get_apartment_costs("apt_1", 2023, 15)
    assert manager_instance.get_apartment_costs("invalid_apt", 2023, 5) is None

def test_has_any_bills_edge_cases(manager_instance):
    with pytest.raises(ValueError, match="Month must be between 1 and 12"):
        manager_instance.has_any_bills("apt_1", 2023, 15)
    with pytest.raises(ValueError, match="Apartment key does not exist"):
        manager_instance.has_any_bills("invalid_apt", 2023, 5)