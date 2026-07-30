from restaurant_backend.models import TableStatus
from restaurant_backend.state import TableStore


def make_store() -> TableStore:
    return TableStore(table_ids=[1, 2, 3])


def test_new_store_all_tables_available() -> None:
    store = make_store()
    assert all(t.status is TableStatus.AVAILABLE for t in store.all_tables())


def test_take_order_marks_table_taken() -> None:
    store = make_store()
    table = store.try_take_order(1, "Pizza", eta_seconds=10)
    assert table is not None
    assert table.status is TableStatus.ORDER_TAKEN
    assert table.food == "Pizza"
    assert table.eta_seconds == 10


def test_take_order_rejected_when_table_already_occupied() -> None:
    store = make_store()
    store.try_take_order(1, "Pizza", eta_seconds=10)
    second = store.try_take_order(1, "Burger", eta_seconds=5)
    assert second is None
    assert store.get(1).food == "Pizza"  # type: ignore[union-attr]


def test_take_order_unknown_table_returns_none() -> None:
    store = make_store()
    assert store.try_take_order(99, "Pizza", eta_seconds=10) is None


def test_complete_order_transitions_from_taken() -> None:
    store = make_store()
    store.try_take_order(2, "Pasta", eta_seconds=1)
    table = store.complete_order(2)
    assert table is not None
    assert table.status is TableStatus.ORDER_COMPLETE


def test_complete_order_is_noop_when_not_taken() -> None:
    store = make_store()
    assert store.complete_order(2) is None


def test_reset_to_available_clears_food_and_eta() -> None:
    store = make_store()
    store.try_take_order(3, "Salad", eta_seconds=1)
    store.complete_order(3)
    table = store.reset_to_available(3)
    assert table is not None
    assert table.status is TableStatus.AVAILABLE
    assert table.food is None
    assert table.eta_seconds is None


def test_reset_is_noop_when_not_complete() -> None:
    store = make_store()
    store.try_take_order(1, "Pizza", eta_seconds=10)
    assert store.reset_to_available(1) is None


def test_tables_progress_independently_and_concurrently() -> None:
    store = make_store()
    store.try_take_order(1, "Pizza", eta_seconds=10)
    store.try_take_order(2, "Burger", eta_seconds=5)
    assert store.get(1).status is TableStatus.ORDER_TAKEN  # type: ignore[union-attr]
    assert store.get(2).status is TableStatus.ORDER_TAKEN  # type: ignore[union-attr]

    store.complete_order(2)
    assert store.get(1).status is TableStatus.ORDER_TAKEN  # type: ignore[union-attr]
    assert store.get(2).status is TableStatus.ORDER_COMPLETE  # type: ignore[union-attr]
