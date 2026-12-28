"""Regression tests for issue #8: ``common_subject_rval`` must stay
``late`` on pytest >= 8.4 (and importable on pytest 9).

These use plain ``@pytest.fixture`` definitions only (no pytest-lambda),
so they exercise ``pytest_common_subject`` itself rather than a third-party
test helper.

The ``late`` mark must land on the function that pytest's ``FixtureDef``
will point at. Attaching it to the object returned by ``pytest.fixture``
is rejected on pytest 9 (``Marks cannot be applied to fixtures``) and,
before 8.4, would mark the wrapper rather than the underlying function,
so ``common_subject_rval`` would no longer be evaluated last.
"""

import pytest

from pytest_common_subject import (
    AsyncCommonSubjectTestMixin,
    CommonSubjectTestMixin,
)


class DescribeLateOrderingSync(CommonSubjectTestMixin):

    @pytest.fixture
    def get_next_val(self):
        counter = 0

        def get_next_val():
            nonlocal counter
            counter += 1
            return counter

        return get_next_val

    @pytest.fixture
    def common_subject(self, get_next_val):
        return get_next_val

    @pytest.fixture
    def first_val(self, get_next_val):
        return get_next_val()

    @pytest.fixture
    def preconditions(self, first_val):
        return first_val

    def it_evaluates_preconditions_before_invoking_subject(
        self, common_subject_rval, first_val
    ):
        assert first_val < common_subject_rval


class DescribeLateOrderingAsync(AsyncCommonSubjectTestMixin):

    @pytest.fixture
    def get_next_val(self):
        counter = 0

        async def get_next_val():
            nonlocal counter
            counter += 1
            return counter

        return get_next_val

    @pytest.fixture
    def common_subject(self, get_next_val):
        return get_next_val

    @pytest.fixture
    async def first_val(self, get_next_val):
        return await get_next_val()

    @pytest.fixture
    async def preconditions(self, first_val):
        return first_val

    async def it_evaluates_preconditions_before_invoking_subject(
        self, common_subject_rval, first_val
    ):
        assert first_val < common_subject_rval
