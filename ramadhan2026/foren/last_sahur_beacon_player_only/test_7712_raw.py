import base64

chunks_7712 = {
    8: 'g4dDNi7qkhc=', 7: 'o3vlLB+RoKw=', 6: 'iaun/feBnUk=', 5: 'ku9xZfRtPDU=',
    1: 'YbX7BYW+wy4=', 2: '9GavfaSpmK4=', 3: 'G3TsgK+sBpQ=', 4: 'IZK4YUrtJOc='
}
data_7712 = b''.join([base64.b64decode(chunks_7712[i]) for i in range(1, 9)])
print('data_7712[16:28]:', data_7712[16:28])

# Let's check if there is asked_beacon anywhere in data_7712!
if b'asked_beacon' in data_7712:
    print('FOUND asked_beacon IN data_7712!')
else:
    print('NOT FOUND')
