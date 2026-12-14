from widgets.inputDialog import inputDialog
from PIL import ImageDraw, ImageFont
from incs.conf.dataWrapper import dataWrapper
from tkinter.messagebox import askquestion
import tkinter.ttk as ttk
from tkinter import DISABLED
import tkinter as Tk

class grouping():
	def checkInit(self, erm, **kwargs):
		
		try:
			p = main.core.struct.cur.execute("select * from `group`")
		except:
			main.core.struct.cur.execute("create table `group` (id integer primary key autoincrement, `name` text not null)")
			main.core.struct.cur.execute("create table `group_residents` (id integer primary key autoincrement, `group_id` integer not null, `name` text not null, `type` text not null)")
		
		nn = None
		p = main
		for i in  p.winfo_children():
			if (type(i) == ttk.Notebook):
				nn = i

		for i in nn.tabs():
			#nn.tab(i, additional= "none")
			print(nn.tab(i))
			print(nn.tab(i, option="text"))
		
g = grouping()

def model_data_loader():
	s = []
	for i in main.core.struct.cur.execute("select `name` from `group`"):
		s.append(i[0])
	return {
		"group" : {
			"type" : "Combo",
			"name" : "Group",
			"values" : s,
			"editable" : True,
		}
	}
	
### == This does all the device stuff

def groupRemComplete(**kwargs):
	#raise Exception(kwargs)
	e = main.core.struct.cur.execute("delete from group_residents where `name` = ? and `type` = 'device'", (kwargs["device"],))
	main.core.struct.set_changed()
	main.updateWindowTitle()
	main.redraw()
	return True
	
def devGroupComplete(**kwargs):
	p = main.core.struct.cur.execute("select count(*) from `group` where `name` = ?", (kwargs["group"],))
	if (p.fetchone()[0] == 0):
		e = main.core.struct.cur.execute("insert into `group` (`name`) values (?)", (kwargs["group"],))
	
	e = main.core.struct.cur.execute("delete from `group_residents` where `name` = ? and `type` = 'device'", (kwargs["device"],))
	e = main.core.struct.cur.execute("insert into `group_residents` (`group_id`, `name`, `type`) select `id`, ?, 'device' from `group` where `name` = ?", (kwargs["device"],kwargs["group"]))

	#raise Exception(kwargs)
	main.core.struct.set_changed()
	main.updateWindowTitle()
	main.redraw()
	return True
	
def moveGroupId(gid, alter):
	#for i in main.core.dia.listDevices():
	for i in main.core.struct.cur.execute("select `name` from `group_residents` where `type` = 'device' and group_id = ?", (gid,)).fetchall():
		
		if (i[0] in main.core.dia.locs):
			p = main.core.dia.locs[i[0]]
			
			main.core.updateDevice(i[0],
				(p[0] - (alter[0]/main.sc.get()), p[1] - (alter[1]/main.sc.get()), p[2], p[3])
			)
		else:
			a = askquestion("Delete device", "Device " + str(i[0]) + " referenced in move but does not exist. Remove from group?")
			if (a == "yes"):
				groupRemComplete(device = i[0])
			
	errwp = []
	for i in main.core.struct.cur.execute("select `name` from `group_residents` where `type` = 'waypoint' and group_id = ?", (gid,)).fetchall():
		if (int(i[0]) in main.core.dia.wp):
			p = main.core.dia.wp[int(i[0])]["loc"]
			main.waypointEditComplete(wName=int(i[0]),
				left=int(p[0]-(alter[0]/main.sc.get())),
				top=int(p[1] -(alter[1]/main.sc.get())))
		else:
			errwp.append(i[0])
			print("Waypoint " + str(i[0]) + " missing from dialog")
		pass
	
	for i in errwp:
		a = askquestion("Delete waypoint", "Waypoint " + str(i[0]) + " referenced in move but does not exist. Remove from group?")
		if (a == "yes"):
			wpGroupRemComplete(wp = int(i[0]))
	
	for i in main.core.struct.cur.execute("select `name` from `group_residents` where `type` = 'group' and group_id = ?", (gid,)).fetchall():
		moveGroupId(int(i[0]), alter)# pass
		
	main.core.struct.set_changed()
	main.updateWindowTitle()
	main.redraw()
	return True

def checkMissingWin(id):
	# Get the BBox
	gps = {}
	errwp = []
	
	b = makeBBox(id)
	
	for i in main.core.struct.cur.execute("select * from group_residents where `group_id` = ?", (id,)).fetchall():
		#print(str(i))
		if (i[1] not in gps):
			gps[i[1]] = [None, None, None, None]
		if (i[3] == "device"):
			pass
				
		elif (i[3] == "waypoint"):
			if (int(i[2]) in main.core.dia.wp):
				pass
			else:
				errwp.append(int(i[2]))
	for i in errwp:
		a = askquestion("Delete waypoint", "Waypoint " + str(i) + " referenced in check but does not exist. Remove from group?")
		if (a == "yes"):
			wpGroupRemComplete(wp = int(i))
			
	#print(id, gps[int(id)])
	m = b
	matched = { "dev": [], "wp" : []}
	for i,j in main.core.dia.locs.items():
		if (j[0] >= m[0] and j[0] <= m[2]):
			if (j[1] >= m[1] and j[1] <= m[3]):
				#print("Matched " + str(i))
				matched["dev"].append(i)
	for i,j in main.core.dia.wp.items():
		if (j['loc'][0] >= m[0] and j['loc'][0] <= m[2]):
			if (j['loc'][1] >= m[1] and j['loc'][1] <= m[3]):
				#print("Matched " + str(i))
				matched["wp"].append(i)

	for i in main.core.struct.cur.execute("select * from group_residents").fetchall():
		#print(i[3], i[2], matched)
		
		if (i[3] == "device"):
			if (i[2] in matched["dev"]):
				matched["dev"].remove(i[2])
		elif (i[3] == "waypoint"):
			if (int(i[2]) in matched["wp"]):
				print("yes")
				matched["wp"].remove(int(i[2]))
	print(matched)
	final = {}
	for i, j in matched.items():
		for k in j:
			final[str(i)+"-"+str(k)] = { "type" : i, "name" : k }
	w = dataWrapper(final)
	d = inputDialog(main, data = {
		"connector_context": {
			"name": "Add These",
			"type": "TreeView",
			"headings": { "type":"Type","name":"Name"},
			"onAdd" : [],
			"varStore": w,
			"value": w.get()
		}
	})
	d.addButton("Add", "add")
	d.passFunc("add", multiGroupComplete, group = id )

def multiGroupComplete(**kwargs):
	print(kwargs)
	d = {
		"machs": [],
		"wps" : [],
	}
	for i in kwargs['connector_context'].values():
		if (i['type'] == "wp"):
			d["wps"].append(int(i['name']))
		else:
			d["machs"].append(i['name'])
	
	gn = main.core.struct.cur.execute("select `name` from `group` where `id` = ?", (kwargs['group'],)).fetchone()
	print(gn[0])
	multiAddComplete(d, group = gn[0]) # And if this works, I'll eat my hat!
	return True
	
def checkGroupDrag(self, **kwargs):
	if ("_group" in kwargs["canTags"]):
		id = None
		for i in kwargs["canTags"]:
			if (i.split(":")[0] == "gid"):
				id = i.split(":")[1]
		down = kwargs["down"]
		up = kwargs["up"]
		self.add_command("Groups", label="Move group " + str(id) + " here", command = lambda id=id, delta=(down.x-up.x,down.y-up.y) : moveGroupId(id, delta))
	
	return self

def redrawPNG(img, offset=(0,0)):
	c = {
		0: (192,192,0),
		1: (0,192,0),
		2: (0,0,192),
		3: (192,0,0)
	}
	l = ImageDraw.Draw(img)
	gps = {}
	grp_chk=[]
	gpNames = {}
	grp_level = {}
	for i in main.core.struct.cur.execute("select * from `group`").fetchall():
		gpNames[i[0]] = i[1]
		grp_level[int(i[0])] = 0
	for i in main.core.struct.cur.execute("select * from group_residents").fetchall():
		if (i[1] not in gps):
			gps[i[1]] = [None, None, None, None]
		if (i[3] == "device"):
			if (i[2] in main.core.dia.locs):
				e = main.core.dia.locs[i[2]]
				if (gps[i[1]][0] is None or e[0] - (e[2]/2) < gps[i[1]][0]):
					gps[i[1]][0] = e[0]-1 -(e[2]/2)
				if (gps[i[1]][1] is None or e[1] - (e[3]/2)  < gps[i[1]][1]):
					gps[i[1]][1] = e[1] - (e[3]/2)-1
				if (gps[i[1]][2] is None or e[0] + (e[2]/2) > gps[i[1]][2]):
					gps[i[1]][2] = e[0]+1 +(e[2]/2)
				if (gps[i[1]][3] is None or e[1] + (e[3]/2)> gps[i[1]][3]):
					gps[i[1]][3] = e[1] + (e[3]/2)+1
				
		elif (i[3] == "waypoint"):
			if (int(i[2]) in main.core.dia.wp):
				e = main.core.dia.wp[int(i[2])]["loc"]
				if (gps[i[1]][0] is None or e[0] < gps[i[1]][0]):
					gps[i[1]][0] = e[0]-1
				if (gps[i[1]][1] is None or e[1] < gps[i[1]][1]):
					gps[i[1]][1] = e[1] -1
				if (gps[i[1]][2] is None or e[0] > gps[i[1]][2]):
					gps[i[1]][2] = e[0]+1
				if (gps[i[1]][3] is None or e[1] > gps[i[1]][3]):
					gps[i[1]][3] = e[1] +1
		elif (i[3] == "group"):
			grp_chk.append([i[1], i[2]])
		#for j in (0,1,2,3):
	for i in grp_chk:
		#askquestion(i,i)
		p = gps[int(i[0])]
		q = gps[int(i[1])]
		if (q[0] is not None):
			if (p[0] is None or q[0] < p[0]):
				p[0] = q[0]-2
			if (p[1] is None or q[1] < p[1]):
				p[1] = q[1] -2
			if (p[2] is None or q[2] > p[2]):
				p[2] = q[2]+2
			if (p[3] is None or q[3] > p[3]):
				p[3] = q[3] +2
			
			if (grp_level[int(i[1])] >= grp_level[int(i[0])]):
				grp_level[int(i[0])] = grp_level[int(i[1])] + 1
		
	f = ImageFont.load_default_imagefont()
	for i,j in gps.items():
		x = (j[0]+j[2]-(offset[0]*2)) / 2
		y = (j[1]+j[3]-(offset[1]*2)) / 2
		l.text(
			(x,y), text=gpNames[i], fill=c[grp_level[i]], font = f)
		l.rectangle((j[0]-offset[0],j[1]-offset[1],j[2]-offset[0],j[3]-offset[1]), outline=c[grp_level[i]])
	
	return img

def makeBBox(scope, old_scans = []):
	ret = [None, None, None, None]
	
	if (scope in old_scans):
		return False
		
	for i in main.core.struct.cur.execute("select a.* from group_residents a join `group` b on a.group_id = b.id where b.id = ?", (scope,)).fetchall():
		if (i[3] == "device"):
			if (i[2] in main.core.dia.dev):
				e = main.core.dia.locs[i[2]]
				if (ret[0] is None or e[0] - (e[2]/2) < ret[0]):
					ret[0] = e[0]-1 -(e[2]/2)
				if (ret[1] is None or e[1] - (e[3]/2)  < ret[1]):
					ret[1] = e[1] - (e[3]/2)-1
				if (ret[2] is None or e[0] + (e[2]/2) > ret[2]):
					ret[2] = e[0]+1 +(e[2]/2)
				if (ret[3] is None or e[1] + (e[3]/2)> ret[3]):
					ret[3] = e[1] + (e[3]/2)+1
				
		elif (i[3] == "waypoint"):
			if (int(i[2]) in main.core.dia.wp):
				e = main.core.dia.wp[int(i[2])]["loc"]
				if (ret[0] is None or e[0] < ret[0]):
					ret[0] = e[0]-1
				if (ret[1] is None or e[1] < ret[1]):
					ret[1] = e[1] -1
				if (ret[2] is None or e[0] > ret[2]):
					ret[2] = e[0]+1
				if (ret[3] is None or e[1] > ret[3]):
					ret[3] = e[1] +1
			pass
		elif (i[3] == "group"):
			e = makeBBox((i[2]), old_scans + [scope])
			if (e is False):
				return False
			if (ret[0] is None or e[0] <= ret[0]):
					ret[0] = e[0]-2
			if (ret[1] is None or e[1] <= ret[1]):
					ret[1] = e[1] -2
			if (ret[2] is None or e[0] >= ret[2]):
					ret[2] = e[0]+2
			if (ret[3] is None or e[1] >= ret[3]):
					ret[3] = e[1] +2
			
	return ret
	
def redrawCore(self, **kwargs):
	core = []
	core.append({"type": "clear",
		"nature": "_group"
	})
	
	self.canvas.delete("_group")
	c = {
		0: (255,255,0),
		1: (0,255,0),
		2: (0,0,255),
		3: (255, 0,0)
	}
	gps = {}
	grp_level = {}
	grp_chk = []
	gpNames = {}
	if (main.core.struct is None):
		return core
		
	for i in main.core.struct.cur.execute("select * from `group`").fetchall():
		gpNames[i[0]] = i[1]
		grp_level[int(i[0])] = 0
	for i in main.core.struct.cur.execute("select a.* from group_residents a join `group` b on a.group_id = b.id").fetchall():
		if (i[1] not in gps):
			gps[i[1]] = [None, None, None, None]
		#nams[i[1]] = i[4]
		if (i[3] == "device"):
			if (i[2] in main.core.dia.dev):
				e = main.core.dia.locs[i[2]]
				if (gps[i[1]][0] is None or e[0] - (e[2]/2) < gps[i[1]][0]):
					gps[i[1]][0] = e[0]-1 -(e[2]/2)
				if (gps[i[1]][1] is None or e[1] - (e[3]/2)  < gps[i[1]][1]):
					gps[i[1]][1] = e[1] - (e[3]/2)-1
				if (gps[i[1]][2] is None or e[0] + (e[2]/2) > gps[i[1]][2]):
					gps[i[1]][2] = e[0]+1 +(e[2]/2)
				if (gps[i[1]][3] is None or e[1] + (e[3]/2)> gps[i[1]][3]):
					gps[i[1]][3] = e[1] + (e[3]/2)+1
				
		elif (i[3] == "waypoint"):
			if (int(i[2]) in main.core.dia.wp):
				e = main.core.dia.wp[int(i[2])]["loc"]
				if (gps[i[1]][0] is None or e[0] < gps[i[1]][0]):
					gps[i[1]][0] = e[0]-1
				if (gps[i[1]][1] is None or e[1] < gps[i[1]][1]):
					gps[i[1]][1] = e[1] -1
				if (gps[i[1]][2] is None or e[0] > gps[i[1]][2]):
					gps[i[1]][2] = e[0]+1
				if (gps[i[1]][3] is None or e[1] > gps[i[1]][3]):
					gps[i[1]][3] = e[1] +1
			pass
		elif (i[3] == "group"):
			grp_chk.append([i[1], i[2]])
		#for j in (0,1,2,3):
	for i in grp_chk:
		#askquestion(i,i)
		p = gps[int(i[0])]
		q = gps[int(i[1])]
		if (q[0] is not None):
			if (p[0] is None or q[0] < p[0]):
				p[0] = q[0]-2
			if (p[1] is None or q[1] < p[1]):
				p[1] = q[1] -2
			if (p[2] is None or q[2] > p[2]):
				p[2] = q[2]+2
			if (p[3] is None or q[3] > p[3]):
				p[3] = q[3] +2
			
			if (grp_level[int(i[1])] >= grp_level[int(i[0])]):
				grp_level[int(i[0])] = grp_level[int(i[1])] + 1
		
	for i,j in gps.items():
		if (j[0] is not None):
			core.append({
				"type": "rectangle",
				"width":4,
				"coords": (j[0], j[1], j[2], j[3]),
				"colour_outer" : c[grp_level[i]],
				"colour_inner": None,
				"tags": ["_group", "gid:"+str(i)],
			})
			core.append({
				"type": "text",
				"coords": (j[0],j[1]),
				"text": gpNames[i],
				"colour" : c[grp_level[i]],
				"angle" : 0,
				"font": ('Arial', 12),
				"anchor": Tk.NW,
				"tags": ["_group", "gid:"+str(i)],
			})
			#op = kwargs["canvas"].create_rectangle(j[0], j[1], j[2], j[3], width=5, outline=c[grp_level[i]])
			#kwargs["canvas"].addtag_withtag("_group", op)
			#kwargs["canvas"].addtag_withtag("gid:"+str(i), op)
			#kwargs["canvas"].lower(op)
			
			#r = kwargs["canvas"].create_text(j[0],j[1],text=gpNames[i],font=('Arial',12),anchor="nw", fill=c[grp_level[i]])
			#kwargs["canvas"].addtag_withtag("_group", r)
			#kwargs["canvas"].addtag_withtag("gid:" + str(i), r)
			#kwargs["canvas"].lower(r)
	return core
	
def devAddWin(s, **kwargs):
	return { "Name" : "Group",
		"Widgets" : model_data_loader()
	}
	
def groupAddWin(**kwargs):
	#raise Exception(kwargs)
	d = inputDialog(main, data = model_data_loader())
	d.addButton("Add", "add")
	d.passFunc("add", devGroupComplete, device= kwargs["device"])

def devAddComplete(**kwargs):
	groupRemComplete(device=kwargs["mName"])
	if (kwargs["group"] != ""):
		devGroupComplete(group = kwargs["group"], device=kwargs["mName"])
	#else:
	#	groupRemComplete(device=kwargs["mName"])
	return True
	
def devEditVarsPopulate(self, w, val, args):
	p = w.data['mName']["obj"].get_key_of_value(args[0])
	aa = main.core.struct.cur.execute("select a.`name` from `group` a join `group_residents` b on a.id = b.group_id where b.`name` = ? and b.`type` = 'device'", (p,)).fetchone()
	if (aa is not None):
		return {"group":  aa[0]}
	return {"group":""}
	return kwargs

### == This does all the waypoint stuff

def wpEditVarsPopulate(self, w, val, args):
	#raise Exception(self,w,val,args)
	for i,j in self.core.dia.wp.items():
			if j["name"] == args[0]:
				wp = i
	#p = w.data['mName']["obj"].get_key_of_value(args[0])
	aa = main.core.struct.cur.execute("select a.`name` from `group` a join `group_residents` b on a.id = b.group_id where b.`name` = ? and b.`type` = 'waypoint'", (wp,)).fetchone()
	if (aa is not None):
		return {"group":  aa[0]}
	return {"group":""}
	
def waypointAddComplete(**kwargs):
	for j,i in main.core.dia.wp.items():
		if (kwargs['wName'] == i["name"]):
			kwargs["wp"] = j
			break

	wpGroupRemComplete(wp=kwargs["wp"])

	if (kwargs["group"] != ""):
		wpGroupComplete(group = kwargs["group"], wp=kwargs["wp"])
	#else:
	#	wpGroupRemComplete(wp=kwargs["wp"])
	return True
	
def waypointEditComplete(**kwargs):
	print(kwargs)
	if ("wp" in kwargs):
		use = "wp"
	elif ("wName" in kwargs):
		use = "wName"
	else:
		raise Exception("Unknown operand")
		
	wpGroupRemComplete(wp=kwargs[use])
	if (kwargs["group"] != ""):
		wpGroupComplete(group = kwargs["group"], wp=kwargs[use])
	return True
	
def wpGroupRemComplete(**kwargs):
	#raise Exception(kwargs)
	e = main.core.struct.cur.execute("delete from group_residents where `name` = ? and `type` = 'waypoint'", (kwargs["wp"],))
	main.core.struct.set_changed()
	main.updateWindowTitle()
	main.redraw()
	return True
	
def wpGroupComplete(**kwargs):
	p = main.core.struct.cur.execute("select count(*) from `group` where `name` = ?", (kwargs["group"],))
	if (p.fetchone()[0] == 0):
		e = main.core.struct.cur.execute("insert into `group` (`name`) values (?)", (kwargs["group"],))
	
	e = main.core.struct.cur.execute("insert into `group_residents` (`group_id`, `name`, `type`) select `id`, ?, 'waypoint' from `group` where `name` = ?", (kwargs["wp"],kwargs["group"]))

	#raise Exception(kwargs)
	main.core.struct.set_changed()
	main.updateWindowTitle()
	main.redraw()
	return True
	
def wpAddComplete(**kwargs):
	wpGroupRemComplete(wp=kwargs["wp"])
	if (kwargs["group"] != ""):
		wpGroupComplete(group = kwargs["group"], wp=kwargs["wp"])
	return True
	
def wpGroupAddWin(**kwargs):
	#raise Exception(kwargs)
	d = inputDialog(main, data = model_data_loader())
	d.addButton("Add", "add")
	d.passFunc("add", wpAddComplete, wp= kwargs["wp"])

def multiAddWin(**kwargs):
	#raise Exception(kwargs)
	d = inputDialog(main, data = model_data_loader())
	d.addButton("Add", "add")
	d.passFunc("add", multiAddComplete, wp= kwargs["sel"])

def multiAddComplete(wp, **kwargs):
	for i in wp["machs"]:
		devAddComplete(mName=i, **kwargs)
	for i in wp["wps"]:
		waypointEditComplete(wp=i, **kwargs) # That SHOULD work!
		pass
	return True
	
def odc(menu, **kwargs):
	#menu.add_separator()
	menu.add_command("Groups", label="Add to group", command = lambda dev=kwargs["dev"].machName: groupAddWin(device=dev))
	menu.add_command("Groups", label="Remove from group", command = lambda dev=kwargs["dev"].machName: groupRemComplete(device=dev))
	return menu
	
def osmm(menu, **kwargs):
	a = "Group " + str(len(kwargs["sel"]["machs"])) + " devices and "+ str(len(kwargs["sel"]["wps"])) + " waypoints"
	menu.add_command("Groups", label=a, command=lambda sel=kwargs["sel"]: multiAddWin(sel = sel))
	return menu
	
def owc(menu, **kwargs):
	menu.add_separator()
	menu.add_command("Groups", label="Add to group", command = lambda wp=kwargs["wp"]: wpGroupAddWin(wp=wp))
	menu.add_command("Groups", label="Remove from group", command = lambda wp=kwargs["wp"]: wpGroupRemComplete(wp=wp))
	return menu

def checkGroupClick(self, **kwargs):
	if ("_group" in kwargs["canTags"]):
		id = None
		for i in kwargs["canTags"]:
			if (i.split(":")[0] == "gid"):
				id = i.split(":")[1]
		
		self.add_command("Groups", label="Check missing group entries " + str(id), command = lambda id=id: checkMissingWin(id))
		self.add_command("Groups", label="Add this group to another", command = lambda id=id: gGroupAddWin(group=id))
		self.add_command("Groups", label="Remove this group from its superior", state=DISABLED, command = lambda id=id: checkMissingWin(id))
	
	return self

def gGroupAddWin(**kwargs):
	#raise Exception(kwargs)
	d = inputDialog(main, data = model_data_loader())
	d.addButton("Add", "add")
	d.passFunc("add", gGroupAddComplete, chg= kwargs["group"])

def gGroupAddComplete(chg, **kwargs):
	if (kwargs["group"] != ""):
		p = main.core.struct.cur.execute("select count(*) from `group` where `name` = ?", (kwargs["group"],))
		if (p.fetchone()[0] == 0):
			e = main.core.struct.cur.execute("insert into `group` (`name`) values (?)", (kwargs["group"],))
	
		s = main.core.struct.cur.execute("select id from `group` where `name` = ?", (kwargs["group"],)).fetchone()
		m = s[0]
	
		re = makeBBox(int(chg), [int(s[0])])
		if (re is False):
			askquestion("Loop detected", "Cannot be done")
			return False
	
	e = main.core.struct.cur.execute("delete from `group_residents` where `name` = ? and `type` = 'group'", (chg,))
	if (kwargs["group"] != ""):
		e = main.core.struct.cur.execute("insert into `group_residents` (`group_id`, `name`, `type`) select `id`, ?, 'group' from `group` where `name` = ?", (int(chg),kwargs["group"]))

	main.core.struct.set_changed()
	main.updateWindowTitle()
	main.redraw()
	return True
	
MANIFEST = {
	"order": 0,
	"events": {
		"onFileLoad": [ g.checkInit ],
		#"onMenuSpawn" : [menu],
		#"onDevEditWinPreDef": [devEditVarsPopulate],
		"onMachineNameSet": [devEditVarsPopulate],
		"onDeviceAddDialog" : [devAddWin],
		"onDeviceAddComplete" : [devAddComplete],
		"onDeviceEditDialog" : [devAddWin],
		"onDeviceEditComplete" : [devAddComplete],
		"onDeviceClick": [odc],
		"onWaypointClick": [owc],
		"onUnknownClick": [checkGroupClick],
		"onUnknownDrag": [checkGroupDrag],
		#"onCanvasRedraw": [redrawCanvas],
		"onCoreRedraw": [redrawCore],
		
		"onWaypointAddDialog" : [devAddWin],
		"onWaypointAddComplete" : [waypointAddComplete],
		"onWaypointEditDialog" : [devAddWin],
		"onWaypointNameSet": [wpEditVarsPopulate],
		"onWaypointEditComplete" : [waypointEditComplete],
		"onExportPNG": [redrawPNG],
		
		"onSelectionMakeMenu" : [osmm]
		#"onAnyClick": [oac],
		#"onDeviceAddDialog" : [devAddWin],
		#"onDeviceEditDialog" : [devAddWin],
		#"onMachineNameSet" : [a]
		
		#"onDeviceAddComplete" : [devAddComplete],
		#"onDeviceEditComplete" : [devAddWin],
	}
}