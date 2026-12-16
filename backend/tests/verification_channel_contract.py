"""The contract every verification channel implementation must satisfy (VS-12 P7.4).

`POB-15` forbids committing the product to a provider, so the guarantee that
matters is not "this vendor works" but *"a later provider cannot change consumer
behaviour"*.  That is what this suite pins: any adapter — shipped today or added
when a provider is selected — is exercised by the same checks.

A subclass sets :meth:`channel` and :attr:`expect_configured`, and inherits
every test.  Nothing here performs a network call; the configured e-mail path is
driven through an injected transport (Architecture §I.3: "an in-memory fake
adapter only — never a network call").
"""

import logging

from common.verification import DeliveryResult


class VerificationChannelContract:
    """Reusable checks for one verification channel implementation."""

    #: True when the adapter under test is expected to accept a delivery.
    expect_configured = True
    #: A destination the adapter is expected to accept.
    sample_destination = "01711111111"
    #: A code that must never surface in a log line.
    sample_code = "864209"

    def channel(self):
        raise NotImplementedError

    def test_declares_a_known_channel_name_and_a_destination_kind(self):
        adapter = self.channel()
        assert adapter.name in ("disabled", "console", "smtp", "http_api")
        assert adapter.destination_kind in ("any", "mobile", "email")

    def test_the_configured_flag_agrees_with_what_send_reports(self):
        adapter = self.channel()
        assert adapter.is_configured() is self.expect_configured
        result = adapter.send(destination=self.sample_destination,
                              code=self.sample_code)
        assert isinstance(result, DeliveryResult)
        assert result.channel == adapter.name
        assert result.ok is self.expect_configured
        if self.expect_configured:
            assert result.provider_reference, "an accepted send names a reference"
        else:
            assert result.error, "a refused send states why"

    def test_send_never_raises_on_empty_input(self):
        adapter = self.channel()
        result = adapter.send(destination="", code="")
        assert isinstance(result, DeliveryResult)
        assert result.ok is False

    def test_an_unconfigured_adapter_states_a_reason(self):
        adapter = self.channel()
        if not adapter.is_configured():
            assert adapter.unavailable_reason().strip()

    def test_no_log_line_carries_the_code_or_the_full_destination(self, caplog):
        adapter = self.channel()
        with caplog.at_level(logging.DEBUG):
            adapter.send(destination=self.sample_destination,
                         code=self.sample_code)
        for record in caplog.records:
            line = record.getMessage()
            assert self.sample_code not in line, line
            assert self.sample_destination not in line, line
