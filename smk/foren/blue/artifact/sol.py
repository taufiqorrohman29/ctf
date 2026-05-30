from itertools import cycle
key = 'sync-key'
key = key.encode()
path_input = 'review_update.dat' 
path_out = 'out.bin'
with open(path_input, 'rb') as f_in, open(path_out, 'wb') as f_out:
	data = f_in.read()
	hasil = bytes(f ^ k for  f, k in zip(data, cycle(key)))
	f_out.write(hasil) 
