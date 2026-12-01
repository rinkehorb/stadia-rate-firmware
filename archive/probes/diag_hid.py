import hid
for d in hid.enumerate(0x1fc9, 0x0135):
    print({k: d.get(k) for k in ('path','vendor_id','product_id','interface_number','usage_page','usage','product_string','release_number')})
dev = hid.device()
try:
    dev.open(0x1fc9, 0x0135)
    print("open OK")
    rd = dev.get_report_descriptor()
    print("report descriptor len:", len(rd))
    print("rd:", bytes(rd).hex())
    dev.close()
except Exception as e:
    print("open err:", repr(e))
