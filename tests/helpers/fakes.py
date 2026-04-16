class FakeQuery:
    def __init__(self, first_result=None, all_result=None, count_result=0):
        self._first_result = first_result
        self._all_result = all_result or []
        self._count_result = count_result
        self.filters = []
        self.ordering = None
        self.offset_value = None
        self.limit_value = None

    def filter(self, *conditions):
        self.filters.append(conditions)
        return self

    def first(self):
        return self._first_result

    def all(self):
        return self._all_result

    def count(self):
        return self._count_result

    def order_by(self, *args, **kwargs):
        self.ordering = (args, kwargs)
        return self

    def offset(self, value):
        self.offset_value = value
        return self

    def limit(self, value):
        self.limit_value = value
        return self


class FakeSession:
    def __init__(self, queries=None):
        self.queries = list(queries or [])
        self.added = []
        self.committed = False
        self.rolled_back = False
        self.flushed = False
        self.refreshed = []
        self.query_calls = 0

    def query(self, *args, **kwargs):
        if self.query_calls >= len(self.queries):
            raise AssertionError("Se realizó una consulta no esperada")
        query = self.queries[self.query_calls]
        self.query_calls += 1
        return query

    def add(self, instance):
        self.added.append(instance)

    def commit(self):
        self.committed = True

    def rollback(self):
        self.rolled_back = True

    def flush(self):
        self.flushed = True

    def refresh(self, instance):
        self.refreshed.append(instance)