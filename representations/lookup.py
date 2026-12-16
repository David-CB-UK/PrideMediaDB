"""
AI assistance disclosure: ChatGPT generated a proposed implementation of the representation lookup function,
including its documentation and logic. The developer reviewed the proposal but is responsible for deciding whether to use it,
understanding its operation, adapting it and independently testing the final implementation.
"""

from .models import Representation


def find_representation(value):
    """
    Find a representation using its canonical code, name or an alias.

    Matching is case-insensitive and ignores surrounding whitespace.
    Returns the matching Representation object, or None if no match exists.
    """

    # Check that the supplied value is text.
    if not isinstance(value, str):
        return None

    # Standardise the search value before comparing it.
    search_value = value.strip().casefold()

    # Do not search for an empty value.
    if not search_value:
        return None

    # Check each representation for a matching code, name or alias.
    for representation in Representation.objects.all():

        searchable_values = [
            representation.code,
            representation.name
        ]

        searchable_values.extend(representation.aliases)

        for searchable_value in searchable_values:

            if searchable_value.strip().casefold() == search_value:
                return representation

    # No matching representation was found.
    return None
