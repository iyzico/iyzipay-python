import unittest
from unittest import mock
from urllib.parse import parse_qs, urlsplit

import iyzipay

OPTIONS = {'api_key': 'api-key', 'secret_key': 'secret-key', 'base_url': 'localhost'}


def sent_query(resource, request):
    with mock.patch('http.client.HTTPSConnection') as connection:
        resource.retrieve(request, OPTIONS)
    method, url = connection.return_value.request.call_args[0][:2]
    assert method == 'GET'
    return parse_qs(urlsplit(url).query)


class RetrievePaymentDetailsTest(unittest.TestCase):
    def query(self, request):
        return sent_query(iyzipay.RetrievePaymentDetails(), request)

    def test_payment_id(self):
        self.assertEqual({'paymentId': ['1']}, self.query({'paymentId': 1}))

    def test_payment_conversation_id(self):
        self.assertEqual({'paymentConversationId': ['order-42']}, self.query({'paymentConversationId': 'order-42'}))

    def test_payment_id_is_used_when_both_are_given(self):
        self.assertEqual({'paymentId': ['1']}, self.query({'paymentId': 1, 'paymentConversationId': 'order-42'}))

    def test_value_is_url_encoded(self):
        self.assertEqual({'paymentConversationId': ['sipariş 4&2']},
                         self.query({'paymentConversationId': 'sipariş 4&2'}))


class ReportingScrollTransactionTest(unittest.TestCase):
    request = {'transactionDate': '2026-12-27', 'documentScrollVoSortingOrder': 'ASC', 'conversationId': '1'}

    def query(self, request):
        return sent_query(iyzipay.ReportingScrollTransaction(), request)

    def test_first_page_without_last_id(self):
        self.assertEqual({'transactionDate': ['2026-12-27'], 'documentScrollVoSortingOrder': ['ASC'],
                          'conversationId': ['1']}, self.query(self.request))

    def test_next_page_with_last_id(self):
        self.assertEqual(['1689853839161'], self.query(dict(self.request, lastId='1689853839161'))['lastId'])


if __name__ == '__main__':
    unittest.main()
