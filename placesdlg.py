"""The place search: one field that searches the user's own places and the
offline atlas while typing, like the command search (Ctrl+K). A place can also
be entered by its coordinates. choose() fills in the place fields of the
dialogs that have them (chart data, transits, default location)."""

import threading

import i18n
import wx
import atlas
import geonames
import intvalidator
import mtexts
import placesearch
import tradoptions

MAXONLINE = 20


def number(parent, low, high, help, width=45):
	c = wx.TextCtrl(parent, -1, '0', validator=intvalidator.IntValidator(low, high), size=(width, -1))
	c.SetMaxLength(len(str(high)))
	c.SetHelpText(i18n.tr(mtexts.txtsplacesdlg[help]))
	c.SetToolTip(i18n.tr(mtexts.txtsplacesdlg[help]))
	return c


class PlacesDlg(wx.Dialog):

	def __init__(self, parent, query=''):
		txts = mtexts.txtsplacesdlg
		super().__init__(parent, title=i18n.tr(txts['Places']), style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER)
		self.places = placesearch.load()	# the user's own
		self.results = []
		self.online = {}	# answers of GeoNames by query
		self.place = None	# the place chosen

		self.query = wx.SearchCtrl(self, -1, style=wx.TE_PROCESS_ENTER)
		self.query.SetDescriptiveText(i18n.tr('Search for a town or city'))
		self.query.SetToolTip(i18n.tr('Name, or name, region or country (e.g. Springfield, Illinois)'))
		self.query.ShowCancelButton(True)

		grey = wx.SystemSettings.GetColour(wx.SYS_COLOUR_GRAYTEXT)
		self.status = wx.StaticText(self, -1, '')
		self.list = wx.ListCtrl(self, -1, size=(690, 300), style=wx.LC_REPORT | wx.LC_SINGLE_SEL)
		for i, (label, width) in enumerate(((txts['Place'], 190), (i18n.tr('Region, country'), 225), (i18n.tr('Coordinates'), 155), (txts['Zone'], 85))):
			self.list.InsertColumn(i, i18n.tr(label), width=width)

		hint = wx.StaticText(self, -1, i18n.tr('★ your own places  ·  Up / Down to select  ·  Enter to choose'))
		hint.SetForegroundColour(grey)
		credit = wx.StaticText(self, -1, i18n.tr('Atlas: GeoNames (CC BY 4.0)'))
		credit.SetForegroundColour(grey)

		self.manualckb = wx.CheckBox(self, -1, i18n.tr('Enter the coordinates'))
		self.manualckb.SetToolTip(i18n.tr('For a place the atlas does not have, or to correct the one selected'))
		self.btnonline = wx.Button(self, -1, i18n.tr('Search online'))
		self.btnonline.SetToolTip(i18n.tr('Ask GeoNames for places the atlas does not have'))
		self.btnremove = wx.Button(self, -1, i18n.tr(txts['Remove']))
		self.btnremove.SetToolTip(i18n.tr('Remove the selected place from your own places'))

		# entering a place by hand
		self.manual = wx.Panel(self)
		self.name = wx.TextCtrl(self.manual, -1, '', size=(170, -1))
		self.name.SetMaxLength(20)
		self.latdeg, self.latmin = number(self.manual, 0, 90, 'HelpLatDeg'), number(self.manual, 0, 59, 'HelpMin')
		self.northsouth = wx.Choice(self.manual, -1, choices=[txts['N'], txts['S']])
		self.londeg, self.lonmin = number(self.manual, 0, 180, 'HelpLonDeg'), number(self.manual, 0, 59, 'HelpMin')
		self.eastwest = wx.Choice(self.manual, -1, choices=[txts['E'], txts['W']])
		self.plusminus = wx.Choice(self.manual, -1, choices=['+', '-'])
		self.zhour, self.zminute = number(self.manual, 0, 12, 'HelpZoneHour'), number(self.manual, 0, 59, 'HelpMin')
		self.alt = number(self.manual, 0, 10000, 'HelpAltitude', 60)
		self.btnadd = wx.Button(self.manual, -1, i18n.tr('Add to your places'))
		for c in (self.northsouth, self.eastwest, self.plusminus):
			c.SetSelection(0)

		def row(*items):
			s = wx.BoxSizer(wx.HORIZONTAL)
			for it in items:
				s.Add(wx.StaticText(self.manual, -1, it) if isinstance(it, str) else it, 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 4)
			return s
		grid = wx.FlexGridSizer(0, 4, 8, 10)
		for label, field in ((txts['Place'], self.name), (txts['Alt'], row(self.alt, 'm')),
				(txts['Lat'], row(self.latdeg, '°', self.latmin, '′', self.northsouth)),
				(txts['Long'], row(self.londeg, '°', self.lonmin, '′', self.eastwest)),
				(txts['GMT'], row(self.plusminus, self.zhour, ':', self.zminute)), (None, self.btnadd)):
			grid.Add(wx.StaticText(self.manual, -1, label+':' if label else ''), 0, wx.ALIGN_CENTER_VERTICAL)
			grid.Add(field, 0, wx.ALIGN_CENTER_VERTICAL)
		self.manual.SetSizer(grid)
		self.manual.Hide()

		self.btnok = wx.Button(self, wx.ID_OK, i18n.tr(mtexts.txtscommon['Ok']))
		self.btnok.SetDefault()
		cancel = wx.Button(self, wx.ID_CANCEL, i18n.tr(mtexts.txtscommon['Cancel']))

		layout = wx.BoxSizer(wx.VERTICAL)
		layout.Add(self.query, 0, wx.EXPAND | wx.ALL, 12)
		layout.Add(self.status, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.BOTTOM, 12)
		layout.Add(self.list, 1, wx.EXPAND | wx.LEFT | wx.RIGHT, 12)
		foot = wx.BoxSizer(wx.HORIZONTAL)
		foot.Add(hint, 0)
		foot.AddStretchSpacer()
		foot.Add(credit, 0, wx.LEFT, 12)
		layout.Add(foot, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.TOP, 12)
		tools = wx.BoxSizer(wx.HORIZONTAL)
		tools.Add(self.manualckb, 0, wx.ALIGN_CENTER_VERTICAL)
		tools.AddStretchSpacer()
		tools.Add(self.btnonline, 0, wx.LEFT, 8)
		tools.Add(self.btnremove, 0, wx.LEFT, 8)
		layout.Add(tools, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.TOP, 12)
		layout.Add(self.manual, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.TOP, 12)
		buttons = wx.BoxSizer(wx.HORIZONTAL)
		buttons.AddStretchSpacer()
		buttons.Add(self.btnok, 0, wx.RIGHT, 8)
		buttons.Add(cancel, 0)
		layout.Add(buttons, 0, wx.EXPAND | wx.ALL, 12)
		self.SetSizerAndFit(layout)

		self.timer = wx.Timer(self)
		self.Bind(wx.EVT_TIMER, lambda e: self.refresh(), self.timer)
		self.Bind(wx.EVT_WINDOW_DESTROY, self.onDestroy)
		self.query.Bind(wx.EVT_TEXT, lambda e: self.timer.StartOnce(150))
		self.query.Bind(wx.EVT_SEARCHCTRL_CANCEL_BTN, lambda e: self.query.SetValue(''))
		self.list.Bind(wx.EVT_LIST_ITEM_SELECTED, lambda e: self.onSelection())
		self.list.Bind(wx.EVT_LIST_ITEM_ACTIVATED, self.onOK)
		self.list.Bind(wx.EVT_LIST_ITEM_RIGHT_CLICK, self.onListMenu)
		self.Bind(wx.EVT_CHAR_HOOK, self.onKey)
		self.manualckb.Bind(wx.EVT_CHECKBOX, self.onManual)
		self.btnonline.Bind(wx.EVT_BUTTON, self.onOnline)
		self.btnremove.Bind(wx.EVT_BUTTON, self.onRemove)
		self.btnadd.Bind(wx.EVT_BUTTON, self.onAdd)
		self.btnok.Bind(wx.EVT_BUTTON, self.onOK)
		self.query.ChangeValue(query)
		self.refresh()
		self.CentreOnParent()
		wx.CallAfter(lambda: self and self.query.SetFocus())

	def onDestroy(self, event):
		if event.GetEventObject() is self:
			self.timer.Stop()
		event.Skip()

	# the list

	def refresh(self, select=None):
		"""Shows the places for the text typed; select: the place to select."""
		self.timer.Stop()
		query = self.query.GetValue().strip()
		if not query:
			self.results = self.places
			status = i18n.tr('Your places: %d') % len(self.places)
		else:
			lookup = atlas.search if tradoptions.get('place_atlas') else lambda q: []
			if query in self.online:
				lookup = lambda q: self.online[q]
			# one letter starts too many places: only the user's own
			self.results = placesearch.search(self.places, query, lookup if len(query) > 1 else lambda q: [])
			status = i18n.tr('Places found: %d') % len(self.results)
			if not self.results:
				status = i18n.tr('No such place. Check the spelling, search online or enter the coordinates.')
		self.status.SetLabel(status)
		self.list.Freeze()
		self.list.DeleteAllItems()
		for i, p in enumerate(self.results):
			self.list.InsertItem(i, ('★ ' if p.saved else '')+p.name)
			for col, text in ((1, p.region), (2, placesearch.coordinates(p)), (3, 'GMT'+p.zone)):
				self.list.SetItem(i, col, text)
		self.list.Thaw()
		if self.results and (query or select is not None):
			self.select(self.results.index(select) if select in self.results else 0)
		self.onSelection()

	def select(self, i):
		self.list.SetItemState(i, wx.LIST_STATE_SELECTED | wx.LIST_STATE_FOCUSED, wx.LIST_STATE_SELECTED | wx.LIST_STATE_FOCUSED)
		self.list.EnsureVisible(i)

	def selected(self):
		i = self.list.GetFirstSelected()
		return self.results[i] if 0 <= i < len(self.results) else None

	def onSelection(self):
		p = self.selected()
		self.btnremove.Enable(p is not None and p.saved)
		self.btnonline.Enable(bool(tradoptions.get('place_online')) and len(self.query.GetValue().strip()) > 2)
		if self.manualckb.GetValue():
			if p is not None:
				self.fillManual(p)
		self.btnok.Enable(p is not None or self.manualckb.GetValue())

	def onKey(self, event):
		key = event.GetKeyCode()
		focus = wx.Window.FindFocus()
		typing = focus is not None and (focus is self.query or focus.GetParent() is self.query)
		if typing and key in (wx.WXK_UP, wx.WXK_DOWN):
			if self.results:
				i = self.list.GetFirstSelected()
				self.select(0 if i == -1 else max(0, min(len(self.results)-1, i+(1 if key == wx.WXK_DOWN else -1))))
		elif typing and key in (wx.WXK_RETURN, wx.WXK_NUMPAD_ENTER):
			if self.timer.IsRunning():
				self.refresh()
			self.onOK(None)
		else:
			event.Skip()

	# the user's own places

	def onListMenu(self, event):
		menu = wx.Menu()
		remove = menu.Append(wx.ID_ANY, i18n.tr(mtexts.txtsplacesdlg['Remove']))
		removeall = menu.Append(wx.ID_ANY, i18n.tr('Remove all your places...'))
		remove.Enable(self.btnremove.IsEnabled())
		removeall.Enable(bool(self.places))
		menu.Bind(wx.EVT_MENU, self.onRemove, remove)
		menu.Bind(wx.EVT_MENU, self.onRemoveAll, removeall)
		self.list.PopupMenu(menu)
		menu.Destroy()

	def confirmed(self, text):
		return wx.MessageBox(text+'\n\n'+i18n.tr(mtexts.txtscommon['AreYouSure']), i18n.tr(mtexts.txtscommon['Confirm']),
			wx.YES_NO | wx.ICON_QUESTION, self) == wx.YES

	def onRemove(self, event):
		p = self.selected()
		if p is not None and p.saved and self.confirmed(p.name):
			self.places = [q for q in self.places if q is not p]
			placesearch.save(self.places)
			self.refresh()

	def onRemoveAll(self, event):
		if self.confirmed(i18n.tr('Your places: %d') % len(self.places)):
			self.places = []
			placesearch.save(self.places)
			self.refresh()

	def keep(self, place):
		"""Adds the place to the user's own; returns it as it is there."""
		places, place = placesearch.add(self.places, place)
		if places is not self.places:
			self.places = places
			placesearch.save(places)
		return place

	# a place entered by hand

	def onManual(self, event):
		self.manual.Show(self.manualckb.GetValue())
		# the dialog grows by the fields: the list keeps its size
		size = self.manual.GetBestSize().height+12
		w, h = self.GetSize()
		self.SetMinSize((-1, -1))
		self.SetSize((w, h+(size if self.manualckb.GetValue() else -size)))
		self.Layout()
		if self.manualckb.GetValue() and self.selected() is None:
			self.name.SetValue(self.query.GetValue().strip()[:20])
		self.onSelection()

	def fillManual(self, p):
		d, m, c = placesearch.parse(p.lat)
		self.latdeg.SetValue(str(d))
		self.latmin.SetValue(str(m))
		self.northsouth.SetSelection('NS'.index(c))
		d, m, c = placesearch.parse(p.lon)
		self.londeg.SetValue(str(d))
		self.lonmin.SetValue(str(m))
		self.eastwest.SetSelection('EW'.index(c))
		h, m = p.zone[1:].split(':')
		self.plusminus.SetSelection('+-'.index(p.zone[0]))
		self.zhour.SetValue(str(int(h)))
		self.zminute.SetValue(str(int(m)))
		self.alt.SetValue(p.alt)
		self.name.SetValue(p.name)

	def manualPlace(self):
		"""The place in the fields, or None (the field that is wrong is shown)."""
		if not self.name.GetValue().strip():
			wx.MessageBox(i18n.tr(mtexts.txtsplacesdlg['PlaceEmpty']), '', wx.OK | wx.ICON_EXCLAMATION, self)
			self.name.SetFocus()
			return None
		if not self.manual.Validate():
			return None
		num = lambda c: int(c.GetValue())
		p = placesearch.Place(self.name.GetValue().strip(),
			placesearch.compose(num(self.londeg), num(self.lonmin), 'EW'[self.eastwest.GetSelection()]),
			placesearch.compose(num(self.latdeg), num(self.latmin), 'NS'[self.northsouth.GetSelection()]),
			'%s%d:%02d' % ('+-'[self.plusminus.GetSelection()], num(self.zhour), num(self.zminute)), str(num(self.alt)), '', False)
		sel = self.selected()
		return p._replace(region=sel.region) if sel is not None and sel.name == p.name else p

	def onAdd(self, event):
		p = self.manualPlace()
		if p is not None:
			p = self.keep(p)
			self.query.ChangeValue('')
			self.refresh(p)

	# GeoNames

	def onOnline(self, event):
		query = self.query.GetValue().strip()
		geonames.Geonames.username = tradoptions.get('place_username') or 'morinastro'
		geo = geonames.Geonames(query, MAXONLINE, mtexts.current)
		self.status.SetLabel(i18n.tr('Searching online...'))
		self.btnonline.Enable(False)

		def ask():
			try:
				found = geo.get_location_info()
			except Exception:
				found = None
			wx.CallAfter(lambda: self and self.onAnswer(query, found))
		threading.Thread(target=ask, daemon=True).start()

	def onAnswer(self, query, found):
		if found:
			self.online[query] = found
		if query != self.query.GetValue().strip():
			return	# another search by now
		self.refresh()
		if found is None:
			self.status.SetLabel(i18n.tr('GeoNames does not answer. Is there an internet connection?'))

	def onOK(self, event):
		p = self.manualPlace() if self.manualckb.GetValue() else self.selected()
		if p is None:
			return
		query = self.query.GetValue().strip()
		if query in self.online and not p.saved and p.alt == '0':
			wait = wx.BusyCursor()
			alt = geonames.Geonames(query, 1, mtexts.current).get_elevation(placesearch.degrees(p.lon), placesearch.degrees(p.lat))
			p = p._replace(alt=str(max(0, int(alt or 0))))
		self.place = self.keep(p)
		self.EndModal(wx.ID_OK)


def choose(dlg, name):
	"""Shows the place search over dlg and fills in its place fields with the
	place chosen; name: its field of the place's name. False if cancelled."""
	pdlg = PlacesDlg(dlg)
	ok = pdlg.ShowModal() == wx.ID_OK
	p = pdlg.place
	pdlg.Destroy()
	if not ok or p is None:
		return False
	name.SetValue(p.name.strip())
	d, m, c = placesearch.parse(p.lon)
	dlg.londeg.SetValue(str(d))
	dlg.lonmin.SetValue(str(m))
	(dlg.placerbE if c == 'E' else dlg.placerbW).SetValue(True)
	d, m, c = placesearch.parse(p.lat)
	dlg.latdeg.SetValue(str(d))
	dlg.latmin.SetValue(str(m))
	(dlg.placerbN if c == 'N' else dlg.placerbS).SetValue(True)
	h, m = p.zone[1:].split(':')
	dlg.pluscb.SetStringSelection(p.zone[0])
	dlg.zhour.SetValue(str(int(h)))
	dlg.zminute.SetValue(str(int(m)))
	dlg.alt.SetValue(p.alt)
	return True
