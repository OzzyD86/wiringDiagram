from incs.colours import colourDirection, Colours

from PIL import Image, ImageDraw, ImageFont
import tkinter as Tk
from incs.config import dataWrapper
from widgets.inputDialog import inputDialog
import json
from copy import copy
from incs.conf import LOCAL
def addDoopOk(s, *args, **kwargs):
	
	#x = kwargs["i"].nametowidget(".").conf # Aha! That's how to do it!
	y = []

	for i in ["left", "top", "bottom", "right"]:
		if (kwargs["pos_" + i] == "1"):
			y.append(i)
	kwargs["i"].add([kwargs["name"],{"name": kwargs["name"],"colour":kwargs["colour"], "pos":y}])
	#s.data
	#x.innerPolicies["connector_context"]["value"][kwargs["name"]] = {
	#	"name": kwargs["name"],
	#	"colour": kwargs["colour"],
	#	"pos": y
	#} 
	return True
	
def addPoodOk(s, *args, **kwargs):
	x = kwargs["i"].nametowidget(".").conf # Aha! That's how to do it!
	y = []

	for i in ["r", "g", "b"]:
		y.append(int(kwargs[i]))
	kwargs["i"].add([kwargs["name"],{ "hex":kwargs["hex"], "rgb":y}])
	#s.data
	#x.innerPolicies["colours"]["value"][kwargs["name"]] = {
	#	"hex": kwargs["hex"],
	#	"rgb": y
	#} # This shouldnt be done here!!
	return True
	
def doop(*args, **kwargs):
	dd = args[0].master.master.data
	if ("colours" in dd):
		vars = {}
		#Tk.messagebox.showerror("",dd["colours"]["obj"].exter_storage)
		for i,j in dd["colours"]["obj"].exter_storage.items():
			vars[i] = i
	else:
		vars ={
			"black":"Black"
		}
	x = inputDialog(args[0], data={
		"name": {
			"name":"Name",
			"type": "Entry",
		},
		"colour": {
			"name":"Colour",
			"type": "Combo",
			"values": vars
		},
		"pos_left":{
			"name":"Left",
			"type": "Checkbox",
			"value": 1
		},
		"pos_top":{
			"name":"Top",
			"type": "Checkbox",
			"value": 1#.policy["contextCollapse"].get()
		},
		"pos_right":{
			"name":"Right",
			"type": "Checkbox",
			"value": 1#.policy["contextCollapse"].get()
		},
		"pos_bottom":{
			"name":"Bottom",
			"type": "Checkbox",
			"value": 1#.policy["contextCollapse"].get()
		}
	})
	x.addButton("OK", "ok")
	x.passFunc("ok", lambda i=args[0], s=x, **kwargs: addDoopOk(**kwargs, i =i,s=s))
	
def pood(*args, **kwargs):
	x = inputDialog(args[0], data={
		"name": {
			"name":"Name",
			"type": "Entry",
		},
		"hex": {
			"name":"Hexadecimal Value",
			"type": "Entry",
		},
		"r":{
			"name":"Red",
			"type": "Entry",
		},
		"g":{
			"name":"Green",
			"type": "Entry",
		},
		"b":{
			"name":"Blue",
			"type": "Entry",
		}
	})
	x.addButton("OK", "ok")
	x.passFunc("ok", lambda i=args[0], s=x, **kwargs: addPoodOk(**kwargs, i =i,s=s))

import incs.conf.i18n #import *

i18n = {
	"font_small": incs.conf.i18n.FONT_SMALL,
	"font_large": incs.conf.i18n.FONT_LARGE,
}

class local_conf(LOCAL):
	
	def __init__(self, master=None):
		self.master = master
		LOCAL.__init__(self)
		#self.outerPolicies = LOCAL().outerPolicies
		
		print(" DEFINATELY STARTED HERE ", self)
		self.policy = {
			"connector_context" : dataWrapper({	"a" : {"a" :"b"}}),
			"colours" : dataWrapper({})
		}
		
		self.roPols = {}
		self.addOption("General", "connector_context", {
			"name": "Connector Contexts",
			"type": "TreeView",
			"headings": { "name":"Name","colour":"Colour", "pos": "Sides"},
			"onAdd" : [doop],
			"varStore": self.policy["connector_context"],
			"value": self.policy["connector_context"].get()
		})
		self.addOption("Test", "colours", {
			"name": "Colours",
			"type": "TreeView",
			"headings": { "hex":"Hex","rgb":"RGB"},
			"onAdd" : [pood],
			"varStore": self.policy["colours"],
			"value": self.policy["colours"].get()
		})

class diagram():
	def __init__(self, wdMaster):
		self.master = wdMaster
		#print(type(self.master))
		#print(self.master.getConfVar("colours"))
		if not (hasattr(self, "conf")):
			self.conf = local_conf(wdMaster)
		else:
			print("Not initialising again!")
		
		self.connector_context = {
			"In": ["left"],
			"Out": ["right"],
			"None": ["left", "right"],
			"Both": ["left", "right"],
			None: ["left", "right", "top", "bottom"]
		}
		self.bounds = [0,0,0,0]
		self.dev = {}
		self.conns = {}
		self.locs = {}
		self.wp = {}
		self.cwps = {}
		self.wp_labelling = Tk.BooleanVar()
		self.wp_labelling.set(True)
		
		self.waypointing = Tk.BooleanVar()
		self.waypointing.set(False)
		
		self.conn_labelling = Tk.BooleanVar()
		self.conn_labelling.set(False)
		
	def addWaypoint(self, key, name, loc):
		self.wp[key] = { "name" : name, "loc" : loc }
		pass
	
	def addConnectionWaypoint(self, conn, wpid, order):
		# THIS WILL NOT WORK! If any values have an order >= order above, then they'll need shifting!
		# Fixed??
		p = []
		if (conn in self.cwps):
			for i in self.cwps[conn]:
				j = i
				if (j["order"] >= order):
					j["order"] += 1
				p.append(j)
			self.cwps[conn] = p
		
		if (conn in self.cwps):
			self.cwps[conn].append({ "wpid" : wpid, "order": order})
		else:
			self.cwps[conn] = [{ "wpid" : wpid, "order": order}]
			
		self.cwps[conn] = sorted(self.cwps[conn], key=lambda x: x["order"])
		pass
		
	def buildWaypointLists(self):
		p = {}
		for i, j in self.conns.items():
			p[i] = { "out": j[0], "in": j[1], "proc" : [] }
			if (i in self.cwps):
				for k in sorted(self.cwps[i], key=lambda kk: kk['order']):
					p[i]["proc"].append(k["wpid"])
					#print(k)
		return p
		
	def clear(self):
		print("I AM CALLED!")
		self.__init__(self.master) # Just makes sense
		
	def addDevice(self, key, dev):
		self.dev[key] = dev
		
	def listDevices(self, rel = False):
		if (rel):
			x = {}
			for i,j in self.dev.items():
				x[i] = j.name
			return x
		return list(self.dev.keys())
	
	def locateDevice(self, dName, pos = (0,0), sz = (50,50)):
		self.locs[dName] = (*pos, *sz)
		
		if ((pos[0] - (sz[0] / 2) - 10) < self.bounds[0]):
			self.bounds[0] = (pos[0] - (sz[0] / 2) - 10)
			
		if ((pos[0] + (sz[0] / 2) + 10) > self.bounds[2]):
			self.bounds[2] = (pos[0] + (sz[0] / 2) + 10) 
			
		if ((pos[1] - (sz[1] / 2) - 10) < self.bounds[1]):
			self.bounds[1] = (pos[1] - (sz[1] / 2) - 10)
			
		if ((pos[1] + (sz[1] / 2) + 10) > self.bounds[3]):
			self.bounds[3] = (pos[1] + (sz[1] / 2) + 10) 
	
	def getDeviceID(self, p):
		for j, i in self.dev.items():
			if (i.name == p):
				return j
		return None
		
	def getDevice(self, key):
		try:
			return self.dev[key]
		except:
			return None
	
	def deleteConnection(self, a):
		_tmp = {}
		for j,i in self.conns.items():
			if not (a == i[0] or a == i[1]):
				_tmp[j] = i
			else:
				print("Deleted", i)
		self.conns = _tmp
	
	def deleteConnectionByID(self, a):
		del self.conns[a]
		
	def addConnection(self, id, a, b):
		if (a[0] not in self.dev):
			return False
		
		if (b[0] not in self.dev):
			return False
			
		_out = self.dev[a[0]]
		_in = self.dev[b[0]]
		
		if (not a[1] in _out.connectors ):
			return False

		if (not b[1] in _in.connectors):
			return False
		
		_out.connectors[a[1]]["connected"] = b
		_in.connectors[b[1]]["connected"] = a
		
		self.conns[id] = ((a,b))
	
	def bbox(self):
		bbox = [0,0,0,0]
		for i in self.locs.items():
			#print(i[1])
			e = i[1]
			if (e[0] - (e[2] /2)< bbox[0]):
				bbox[0] = e[0] - (e[2] /2)
				
			if (e[0] + (e[2]/2) > bbox[2]):
				bbox[2] = e[0]+(e[2]/2)
				
			if (e[1] - (e[3]/2) < bbox[1]):
				bbox[1] = e[1] - (e[3]/2)
				
			if (e[1] + (e[3] /2) > bbox[3]):
				bbox[3] = e[1] + (e[3] / 2)
			#pass
		
		for i in self.wp.items():
			e =(i[1]["loc"])
			#print(e)
			#print(bbox)
			#e = i[1]
			if (e[0] < bbox[0]):
				bbox[0] = e[0]
				
			if (e[0] > bbox[2]):
				bbox[2] = e[0]
				
			if (e[1] < bbox[1]):
				bbox[1] = e[1]
				
			if (e[1] > bbox[3]):
				bbox[3] = e[1]
			#pass
			
		#for i in bbox:
		#	i = i * 
		return bbox
		#return [bbox[0]-100, bbox[1] -100, bbox[2]+100,bbox[3]+100]
		
	def objMk(self, dr, p, dms = (0,0,1,1), _type = 1, honour_db = False, offset = (0,0), connector_names = False, highlight_connected = False):
		cc = (self.master.getConfVar("connector_context"))
		cl = (self.master.getConfVar("colours"))
		try:
			f = ImageFont.load_default_imagefont()
		except:
			f = ImageFont.load_default() #_imagefont()
		poss = { "left": [], "right": [], "top": [], "bottom" : [] }

		if (type(dr) is ImageDraw.ImageDraw):
			a = 1
		elif (type(dr) is Tk.Canvas):
			a = 2
		elif (dr is None):
			a = 3
			ob_list = []
		else:
			a = 0
			raise Exception("Unplacable")
	
		if (_type in [0, 1]):
			if (_type == 0):
				ct = 0
				nat = ["left", "right"]
				for i in p.connectors.keys():
					poss[nat[ct%len(nat)]].append(i)
					ct+=1
			#print(poss)

			if (_type == 1):
				ct = 0
				#nat = ["left", "right"]
				for i in p.connectors.keys():
					if (p.connectors[i]['direction'] in self.connector_context):
						x = self.connector_context[p.connectors[i]['direction']]
					else:
						x = self.connector_context[None]

					poss[x[ct%len(x)]].append(i)
					ct+=1
			#print(poss)
		else:
			pass

		outmap = {}
	
		for fa, fb in poss.items():
			an = Tk.E#CENTER
			tt = (0,0)
			to = (0,0)
			os = (0,0)
			ln = len(fb)
			ct = 0
			if (fa in ["left", "top"]):
				if (fa in ["left"]):
					an = Tk.E
					to = (-5,0)
				else:
					an = Tk.S
					to = (0,-5)
				os = (- (dms[2]/2)-2.5, - (dms[3]/2)-2.5)
			elif (fa in ["right"]):
				an = Tk.W
				to = (5,0)
				os = ((dms[2]/2)+2.5, - (dms[3]/2))
			elif (fa in ["bottom"]):
				an = Tk.N
				to = (0,5)
				os = (-(dms[2]/2), (dms[3]/2)+2.5)
			else:
				os = (0,0)
			
			for fc in fb:
				#print(fc)
				if (fa in ["left", "right"]):
					ro = 0
					os = (os[0], (-dms[3] /2) + ((ct+1) / (ln+1) * dms[3]))
				if (fa in ["top", "bottom"]):
					ro=90
					os = ((-dms[2] /2) + ((ct+1) / (ln+1) * dms[2]), os[1])
				lf = dms[0] + os[0]
				tp = dms[1] + os[1]
				
				if (p.connectors[fc]["direction"] in cc):
					cco = cc[p.connectors[fc]["direction"]]
				else:
					cco = cc['None']

				if (cco['colour'] in cl):
					#print(cl[cco['colour']])
					if (a == 2):
						c = cl[cco['colour']]['hex']
					else:
						c = tuple(cl[cco['colour']]['rgb'])
				else:
					c = colourDirection(p.connectors[fc]["direction"], a==2)
				
				if (a == 3):
					if (highlight_connected):
						if (fc in p.connectors and p.connectors[fc]["connected"] is not None):
							tc = (255,0,0)
						else:
							tc = (0,0,0)
					else:
						tc = (0,0,0)
				else:
					if (highlight_connected):
						if (fc in p.connectors and p.connectors[fc]["connected"] is not None):
							tc = "#FF0000"
						else:
							tc = "#000000"
					else:
						tc = "#000000"
					
				if (a==1):
					dr.rectangle((lf-2.5+offset[0], tp-2.5+offset[1], lf + 2.5+offset[0], tp+2.5+offset[1]), outline=c)
				elif (a==2):
					op = dr.create_rectangle(lf-2.5, tp-2.5, lf + 2.5, tp+2.5, outline=c)
					dr.addtag_withtag("_conn", op)
					dr.addtag_withtag("c:"+p.machName+"."+fc, op)
					if (connector_names):
						otx = dr.create_text(lf+to[0],tp+to[1],text=fc,font=i18n["font_small"],angle=ro,anchor=an, fill=tc)
						dr.addtag_withtag("_conn", otx)
						dr.addtag_withtag("c:"+p.machName+"."+fc, otx)
					#print(fc)
				elif(a==3):
					ob_list.append({
						"type": "rectangle",
						"coords": (lf-2.5, tp-2.5, lf + 2.5, tp+2.5),
						"colour_outer" : c,
						"colour_inner": None,
						"tags": ["_conn", "c:"+p.machName+"."+fc],
					})
					if (connector_names):
						ob_list.append({
							"type": "text",
							"coords": (lf+to[0],tp+to[1]),
							"text": fc,
							"colour" : tc,
							"angle" : ro,
							"font": i18n["font_small"],
							"anchor": an,
							"tags": ["_conn", "c:"+p.machName+"."+fc],
						})
				ct += 1
				outmap[fc] = (lf,tp)

		if (a==1):
			dr.rectangle(
				(dms[0]-(dms[2]/2)+offset[0], dms[1] - (dms[3]/2)+offset[1],
				dms[0]+(dms[2]/2)+offset[0], dms[1] + (dms[3]/2)+offset[1]),
				outline=(0,0,0)
			)
			dr.text((dms[0]+offset[0],dms[1]+offset[1]), p.name,font=f,fill=(0,0,0), anchor="mm")
	
		elif (a == 2):
			rct = dr.create_rectangle(
				dms[0]-(dms[2]/2), dms[1] - (dms[3]/2),
				dms[0]+(dms[2]/2), dms[1] + (dms[3]/2),
				outline="black"
			)
			dr.addtag_withtag("mn:"+p.machName, rct)
			dr.addtag_withtag("_dev", rct)
			tx = dr.create_text(dms[0],dms[1],text=p.name,font=i18n["font_large"])
			dr.addtag_withtag("mn:"+p.machName, tx)
			dr.addtag_withtag("_dev", tx)
		elif (a==3):
			ob_list.append({
				"type": "rectangle",
				"coords": (dms[0]-(dms[2]/2), dms[1] - (dms[3]/2),
					dms[0]+(dms[2]/2), dms[1] + (dms[3]/2)),
				"colour_outer" : (0,0,0),
				"colour_inner": None,
				"tags": ["mn:"+p.machName, "_dev"],
			})
			ob_list.append({
				"type": "text",
				"coords": (dms[0],dms[1]),
				"text": p.name,
				"colour" : (0,0,0),
				"angle" : 0,
				"font": i18n["font_large"],
				"anchor": "center",
				"tags": ["mn:"+p.machName, "_dev"],
			})
			return [outmap, ob_list]
		return outmap
		
	def buildCore(self, local, sc = 1):
		dr_list = []
		dr_list.append({"type": "clear", "nature" : "_dev"})
		dr_list.append({"type": "clear", "nature" : "_conn"})
		dr_list.append({"type": "clear", "nature" : "_wire"})
		olines = {}
		q2 = []

		d = self
		q = d.bbox()
		for t, i in enumerate(q):
			if (t in [0, 1]):
				a = -10
			else:
				a = 10
			q2.append((i * sc) + a)

		a = d.buildWaypointLists()

		for i in d.listDevices():
			if (i in d.locs):

				if (d.getDevice(i) is not None):
					oo, obj_l = local.op_config.fetch(local.conf.policy["objMk"].get(), "objMk", "builtin")["func"](None, d.getDevice(i), d.locs[i], connector_names = local.conn_labelling.get())

					dr_list += obj_l
					d.getDevice(i).drwConnPos = oo
		for k,i in d.conns.items():
			p =0
			pin = None
			pout = None
			if (d.getDevice(i[0][0]) is not None):
				pin = d.getDevice(i[0][0]).connectors[i[0][1]]["direction"]
			else:
				p+=1
			
			if (d.getDevice(i[1][0]) is not None):
				pout = d.getDevice(i[1][0]).connectors[i[1][1]]["direction"]
			else:
				p+=1
			
			if (pin == pout):
				if (pin is not None):
					print("Plugged " + str(pin) + " into " + str(pout) + " with", i)
		
			if (p == 0):
				n = []
				cs = []
				st = d.getDevice(i[0][0]).drwConnPos[i[0][1]]
				fn =  d.getDevice(i[1][0]).drwConnPos[i[1][1]]
				if (k in d.cwps):
					for l in d.cwps[k]:
						#print(l)
						if (l["wpid"] in d.wp):
							n += d.wp[l["wpid"]]["loc"]
							cs.append(l["wpid"])
			
				if (self.waypointing.get()):
					if (len(cs) > 1):
						#print(cs)
						dr_list.append({
							"type": "line",
							"coords": (*st, *n[0:2]),
							"colour" : (0,0,0),
							"width" : 1,
							"tags": ["_wire", "BEGIN", "wid:" + str(k), st],
						})

						dr_list.append({
							"type": "line",
							"coords": (*n[-2:] , *fn),
							"colour" : (0,0,0),
							"width" : 1,
							"tags": ["_wire", "END", "wid:" + str(k), st],
						})

						for m in range(len(cs)-1):
							q = (cs[m], cs[m+1])
							if ((cs[m], cs[m+1]) in olines):
								olines[cs[m], cs[m+1]] += 1
							elif ((cs[m+1], cs[m]) in olines):
								olines[cs[m+1], cs[m]] += 1
							else:
								olines[cs[m], cs[m+1]] = 1
					else:
						
						if (len(n) == 0):
							dr_list.append({
								"type": "line",
								"coords": (*st, *n, *fn),
								"colour" : (0,0,0),
								"width" : 1,
								"tags": ["_wire", "wid:" + str(k), "straight_line"],
							})
								
						else:
							o = 0
							nn = []
							t = []
							n.append(fn)
							for i in n:
								t.append(i)
								o+=1
								if ((o%2)==0):
									nn.append(tuple(t))
									t= []
							if (len(t) > 0):
								nn.append(t)
							o=0
							for i in nn:
						
								if (o == 0):
									can = ["BEGIN"]
								elif (o == len(nn)-1):
									can = ["END"]
								else:
									can = []
								#s = self.canvas.create_text(250,150,text=n)
								#return
								dr_list.append({
									"type": "line",
									"coords": (*st, *i),
									"colour" : (0,0,0),
									"width" : 1,
									"tags": ["_wire", "bendy_line", cs, "wid:" + str(k)] + can,
								})

								#r = self.canvas.create_line(st,i, fill="black")
								#if (o == 0):
								#	self.canvas.addtag_withtag("BEGIN", r)
								o+= 1
								st = i

				else:
					dr_list.append({
						"type": "line",
						"coords": (*st, *fn),
						"colour" : (0,0,0),
						"width" : 1,
						"tags": ["_wire"],
					})

			
		if (local.waypointing.get()):
			for m,n in olines.items():

				dr_list.append({
					"type": "line",
					"coords": (*d.wp[m[0]]["loc"], *d.wp[m[1]]["loc"]),
					"colour" : (0,0,0),
					"width" : n,
					"tags": ["_wire", "wp_bridge", "br:"+str(m[0])+":"+str(m[1]), st],
				})
				
		dr_list.append({"type": "clear", "nature" : "_wp"})
		if (local.wp_labels.get()):
			for i,j in d.wp.items():
					dr_list.append({
						"type": "text",
						"coords": (j["loc"][0],j["loc"][1]),
						"text": j['name'],
						"colour" : (0,0,0),
						"angle" : 0,
						"font": ('Arial', 8),
						"anchor": Tk.E,
						"tags": ["_wp", "wn:" + str(i), j],
					})

		return dr_list, q2

	def exportPng(self, ancs = [], **kwargs):
		
		dr_list, self.bounds = self.buildCore(local = kwargs['local'])
		#print(dr_list, self.bounds)
		
		olines = {}
		a = self.buildWaypointLists()
		
		#print(self.bounds)
		
		#for i,j in self.wp.items():
		#	l = j['loc']
		#	if (l[0] < self.bounds[0]):
		#		self.bounds[0] = l[0] - 5
		#	if (l[1] < self.bounds[1]):
		#		self.bounds[1] = l[1] - 5
		#	if (l[0] > self.bounds[2]):
		#		self.bounds[2] = l[0] + 5
		#	if (l[1] > self.bounds[3]):
		#		self.bounds[3] = l[1] + 5
				
		w = int(self.bounds[2] - self.bounds[0])
		h = int(self.bounds[3] - self.bounds[1])
		im = Image.new("RGB", (w,h), (255,255,255))
		for i in ancs:
			im = i(im, (self.bounds[0], self.bounds[1]))
			
		f = ImageFont.load_default_imagefont()
		dr = ImageDraw.Draw(im)
	
		d = self
		for k,i in self.conns.items():
			p =0
			pin = None
			pout = None
			if (self.getDevice(i[0][0]) is not None):
				pin = self.getDevice(i[0][0]).connectors[i[0][1]]["direction"]
			else:
				p+=1
			
			if (self.getDevice(i[1][0]) is not None):
				pout = self.getDevice(i[1][0]).connectors[i[1][1]]["direction"]
			else:
				p+=1
			
			if (pin == pout):
				if (pin is not None):
					print("Plugged " + str(pin) + " into " + str(pout) + " with", i)
		
			if (p == 0):
				n = []
				cs = []
				st = self.getDevice(i[0][0]).drwConnPos[i[0][1]]
				fn =  self.getDevice(i[1][0]).drwConnPos[i[1][1]]
				if (k in self.cwps):
					#print(k)
					for l in self.cwps[k]:
						#print(l)
						if (l["wpid"] in self.wp):
							n += self.wp[l["wpid"]]["loc"]
							cs.append(l["wpid"])
							#print(d.wp[l["wpid"]]["loc"])
				#print(n)

				if (self.waypointing.get()):
					if (len(cs) > 1):
						#print(cs)

						#dr.line((st[0]-self.bounds[0], st[1]-self.bounds[1],n[0]-self.bounds[0],n[1]-self.bounds[1]), fill=(0,0,0))
						#dr.line((n[-2]-self.bounds[0], n[-1]-self.bounds[1] ,fn[0]-self.bounds[0], fn[1]-self.bounds[1]), fill=(0,0,0))
	
						for m in range(len(cs)-1):
							q = (cs[m], cs[m+1])
							#print(q)
							if ((cs[m], cs[m+1]) in olines):
								olines[cs[m], cs[m+1]] += 1
							else:
								olines[cs[m], cs[m+1]] = 1
					#else:
						#print(st,fn)
						#print("n:",n)
						#if (len(n) == 0):
						#	dr.line((st[0]-self.bounds[0], st[1]-self.bounds[1],fn[0]-self.bounds[0], fn[1]-self.bounds[1]), fill=(0,0,0))
						#else:
						#	dr.line((st[0]-self.bounds[0], st[1]-self.bounds[1],n[0]-self.bounds[0],n[1]-self.bounds[1]), fill="black")
						#	dr.line((n[0]-self.bounds[0], n[1]-self.bounds[1],fn[0]-self.bounds[0], fn[1]-self.bounds[1]), fill="black")
				#else:
					#dr.line((st[0]-self.bounds[0], st[1]-self.bounds[1],fn[0]-self.bounds[0], fn[1]-self.bounds[1]), fill=(0,0,0))
		
		#if (self.waypointing.get()):
		#	for m,n in olines.items():
		#		dr.line((self.wp[m[0]]["loc"][0]-self.bounds[0],
		#			self.wp[m[0]]["loc"][1]-self.bounds[1], 
		#			self.wp[m[1]]["loc"][0]-self.bounds[0],
		#			self.wp[m[1]]["loc"][1]-self.bounds[1]), width=n, fill=(0,0,0))
		
		#if (self.wp_labelling.get()):
		#	for i,j in self.wp.items():
		#		dr.text((j["loc"][0]-self.bounds[0],j["loc"][1]+self.bounds[1]), j["name"],font=f,fill=(0,0,0), anchor="mm")

		for i in dr_list:
			if (i['type'] in ["rectangle"]):
				dr.rectangle((i['coords'][0]-self.bounds[0], i['coords'][1]-self.bounds[1], i['coords'][2]-self.bounds[0], i['coords'][3]-self.bounds[1]), outline=i['colour_outer'])
			elif (i['type'] in ["text"]):
				dr.text((i['coords'][0]-self.bounds[0], i['coords'][1]-self.bounds[1]), text=i['text'], font=f, fill=i['colour'])	# No angle or anchoring
			elif(i['type'] in ["line"]):
				j = []
				for k in i['coords']:
					print(type(k), k)
					if (type(k) is tuple):
						for l in k:
							j.append(l)
					else:
						j.append(k)
						
				print(i['coords'], j)
				dr.line((j[0]-self.bounds[0], j[1]-self.bounds[1], j[2]-self.bounds[0], j[3]-self.bounds[1]), fill=i['colour'], width=i['width'])
			
			else:
				print(i)

		return im
