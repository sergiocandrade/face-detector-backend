class NotFoundError(LookupError):
    """A requested record, or a parent it depends on, does not exist."""

    def __init__(self, kind: str, record_id: str):
        super().__init__(f"{kind} {record_id!r} not found")
        self.kind = kind
        self.record_id = record_id
