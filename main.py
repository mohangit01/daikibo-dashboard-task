# ---------------------------------------
# Daikibo Data Unification Project
# ---------------------------------------
# This program converts two different JSON formats
# into one unified structure and verifies it using tests.

import json
import unittest
import datetime


# ---------------------------------------
# STEP 1: Load JSON Files (IMPORTANT FIX)
# ---------------------------------------
# We use encoding="utf-8" to avoid Unicode errors
# (especially for characters like 'ō' in keiyō)

with open("./data-1.json", "r", encoding="utf-8") as f:
    jsonData1 = json.load(f)

with open("./data-2.json", "r", encoding="utf-8") as f:
    jsonData2 = json.load(f)

with open("./data-result.json", "r", encoding="utf-8") as f:
    jsonExpectedResult = json.load(f)


# ---------------------------------------
# STEP 2: Convert Format 1 → Unified Format
# ---------------------------------------
def convertFromFormat1(jsonObject):

    # location is a single string → split into parts
    locationParts = jsonObject["location"].split("/")

    result = {
        "deviceID": jsonObject["deviceID"],
        "deviceType": jsonObject["deviceType"],

        # already in milliseconds → no conversion needed
        "timestamp": jsonObject["timestamp"],

        # build structured location
        "location": {
            "country": locationParts[0],
            "city": locationParts[1],
            "area": locationParts[2],
            "factory": locationParts[3],
            "section": locationParts[4]
        },

        # rename fields to match final format
        "data": {
            "status": jsonObject["operationStatus"],
            "temperature": jsonObject["temp"]
        }
    }

    return result


# ---------------------------------------
# STEP 3: Convert Format 2 → Unified Format
# ---------------------------------------
def convertFromFormat2(jsonObject):

    # timestamp is ISO format → convert to milliseconds
    try:
        # format with milliseconds
        dt = datetime.datetime.strptime(
            jsonObject["timestamp"], "%Y-%m-%dT%H:%M:%S.%fZ"
        )
    except:
        # fallback (without milliseconds)
        dt = datetime.datetime.strptime(
            jsonObject["timestamp"], "%Y-%m-%dT%H:%M:%SZ"
        )

    # convert to epoch milliseconds
    timestamp = int((dt - datetime.datetime(1970, 1, 1)).total_seconds() * 1000)

    result = {
        "deviceID": jsonObject["device"]["id"],
        "deviceType": jsonObject["device"]["type"],
        "timestamp": timestamp,

        # already structured
        "location": {
            "country": jsonObject["country"],
            "city": jsonObject["city"],
            "area": jsonObject["area"],
            "factory": jsonObject["factory"],
            "section": jsonObject["section"]
        },

        # data already matches required format
        "data": jsonObject["data"]
    }

    return result


# ---------------------------------------
# STEP 4: Detect Format Automatically
# ---------------------------------------
def main(jsonObject):

    # Format 2 contains "device" key
    if jsonObject.get("device") is not None:
        return convertFromFormat2(jsonObject)

    # otherwise → Format 1
    return convertFromFormat1(jsonObject)


# ---------------------------------------
# STEP 5: Test Cases
# ---------------------------------------
class TestSolution(unittest.TestCase):

    # sanity check
    def test_sanity(self):
        result = json.loads(json.dumps(jsonExpectedResult))
        self.assertEqual(result, jsonExpectedResult)

    # test Format 1
    def test_dataType1(self):
        result = main(jsonData1)
        self.assertEqual(
            result,
            jsonExpectedResult,
            "Conversion from Format 1 failed"
        )

    # test Format 2
    def test_dataType2(self):
        result = main(jsonData2)
        self.assertEqual(
            result,
            jsonExpectedResult,
            "Conversion from Format 2 failed"
        )


# ---------------------------------------
# STEP 6: Run Tests
# ---------------------------------------
if __name__ == "__main__":
    unittest.main()