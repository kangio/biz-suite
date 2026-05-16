import re

from django.db import transaction


def next_sequential_code(model, prefix, width=3, filter_kwargs=None, field_name="code"):
    filter_kwargs = filter_kwargs or {}
    pattern = re.compile(rf"^{re.escape(prefix)}(\d+)$", re.IGNORECASE)
    max_number = 0

    with transaction.atomic():
        rows = (
            model.objects.select_for_update()
            .filter(**filter_kwargs)
            .values_list(field_name, flat=True)
        )
        for value in rows:
            match = pattern.match(value or "")
            if match:
                max_number = max(max_number, int(match.group(1)))
        return f"{prefix}{max_number + 1:0{width}d}"
