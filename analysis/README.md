# Data structures
## Airport data
```
{
  "<Airport code>": {
    "Name": "Billund Airport",
    "Country": "Denmark",
    "Latitude": 10.000,
    "Longitude": 20.000
}
```

## List of Danish airport codes
```
[ <Airport code> ]
```

## Traffic data
```
{
    "<From Airport code>": {
        "<To Airport code>": {
            "<Period>": {
                "<Measure>": {
                    "Passengers": 10000
                }
            }   
        }
    }
}
```

## Airport distance
```
[
    {
        "FromCode": "<From Airport Code>",
        "ToCode": "<To Airport Code>",
        "FromLatitude": <float>,
        "FromLongitude": <float>,
        "ToLatitude": <float>,
        "ToLongitude": <float>,
        "DistanceKm": <float>
    }
]
```