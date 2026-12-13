import unittest
from receipt_parser import extract_items_with_price


class ReceiptTests(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(extract_items_with_price(""), [])

    def test_two_products_without_grand_total(self):
        text = "Coffee 25.00\nBread 30.00\nTotal 55.00"
        self.assertEqual(extract_items_with_price(text), [
            {"item": "coffee", "price": 25.0},
            {"item": "bread", "price": 30.0},
        ])

    def test_price_on_next_line(self):
        self.assertEqual(extract_items_with_price("Coffee\n25.00"),
                         [{"item": "coffee", "price": 25.0}])


if __name__ == "__main__":
    unittest.main()
