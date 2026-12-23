# BCQoLLcarsKeys.py - the LCARS Configure > Controls page "H4c" (agent-jobs/work/controls-h4c-ref/BUILD-BRIEF.md,
# concept-H4c.png / H4c.html: 1920x1080 mock, LCARS mock px = html px / 1.5).
# Python 1.5.2.  A loose module, started like BCQoLLcarsMP: BCQoLRuntime copies the names of BCLcars into this module
# and our private names (_Y..) into BCLcars (handlers are looked up as "BCLcars.<name>"), then calls YInstall().
#
# Hosting: BCLcars._SPlaceKeyboard (looked up by name by KeyboardTabHook and by the screen build) is replaced in the
# BCLcars module dict by _YPlaceKeyboard: the original runs first, then the stock keyboard pane's children and the
# stock key list window are hidden (SetNotVisible, never deleted: stock handlers still walk them) and our root is
# built inside the stock keyboard pane (pConfigurePane child 1), so it dies with it.  Any error logs, undoes what was
# done and leaves the stock-in-LCARS page for the rest of the session.
#
# Behaviour is the stock behaviour, done directly:
#   row click   -> a TGStringEvent (ET_OKAY, the row's string) to KeyboardConfig.ChangeKeyCommand(<stock list window>, ev):
#                  the stock "press a key" modal.  KeyboardConfig.RefreshCurrentButtons (called after every bind / clear)
#                  is wrapped to redraw our rows.
#   keys shown  -> App.g_kKeyboardBinding.GetNumKeys / FindKey on the row's (event, kind, value) - the stock
#                  GetKeyboardKeyText lookups (the ITS player's KeyInUse uses the same two calls).  ITS rows: BCQoLTorpedo.KeyOf.
#   tabs        -> the stock ShowXxxControls row lists (the hidden stock list is switched too, so g_pcKeyboardConfigPane
#                  remembers the tab exactly as stock does)
#   DEFAULT     -> what stock DefaultKeyboardConfig (and BCQoLTorpedo's replacement) does, without the screen rebuild
#   LOAD / SAVE KEYS -> keybind layouts in options.cfg ([Key Layout <name>] + [Configure LCARS] KeyLayoutList), the
#                  store the LCARS profiles use (ProfSave: SetStringValue + SaveConfigFile)
#   key changes are written at once: App.g_kKeyboardBinding.GenerateMappingFile() (stock SaveKeyboardConfig / LostFocus)
#                  and BCQoLTorpedo.SaveActionKeys() for the ITS rows.  There is no Save / Cancel button on this page.
#   Shift combos (phase 1): in the bind modal a key-DOWN of a capital letter is bound at once (Shift+C binds 'C').
#   slots (k1): each cell is its own click target (KEY 1 / KEY 2 / PAD; the action cell = the first empty key slot).
#                  The engine keeps an action's keys newest first and drops the oldest past SetMaxBoundKeys (3 with
#                  ControllerNX b8), so the page keeps its own slot order: [ControlsNX] <action>|<key1>,<key2>,<pad> in
#                  options.cfg, read on every build and reconciled with FindKey (a key no longer bound is dropped, a bound key
#                  not in the saved order fills the first empty slot of its kind, oldest first).  After the stock modal binds,
#                  the row is set to exactly its slots (the new key in the clicked slot, the others untouched) with the
#                  least important key bound first, so an engine drop never takes KEY 1 / KEY 2 / PAD.  The modal's Clear
#                  Keys clears the clicked slot only.
# Off switch: [Configure LCARS] ControlsPage|0 = the stock page hosted in LCARS (as before).  Default on.

import math
import string
import sys

Y_FADE_IN = 0.12
Y_FADE_OUT = 0.2

# ---- colours (H4c.html) -----------------------------------------------------------------
Y_FRAME = '#6b66cc'
Y_TAB1 = '#a39fd9'		# MISC.
Y_TAB = '#8682d0'		# MENU / CAMERA / LOAD KEYS / SAVE KEYS
Y_ORANGE = '#ff9933'	# DEFAULT
Y_F2 = '#9c98d4'		# header labels, scroll pills, CLICK TO REBIND
Y_INK = '#10103c'
Y_TITLE = '#8b74e0'
Y_ROWTAB = '#8b74e0'
Y_ROWBG = '#1d1a3a'
Y_ROWHOT = '#3b3670'
Y_CHIP = '#3b3670'
Y_CHIPHOT = '#1212c8'
Y_CHIPTXT = '#e9e7f5'
Y_ACT = '#8b74e0'
Y_WHITE = '#ffffff'
Y_PADL = '#d8d6f0'
Y_WARN = '#ff9a2e'
Y_ABXY = ('#4fc35a', '#e8574a', '#4a86e8', '#f0c832')	# EXEMPT (colour manager): the physical controller face colours
Y_STICK = '#55556a'		# LS / RS chips (B3 mock)
Y_DIM_A = 0.5			# the quit-dialog dim (the quit design E had a 50 % dim; GUESS, check against the rest of the page)

# ---- geometry, LCARS mock px (html px / 1.5) ---------------------------------------------
Y_PAGE = (196.0, 176.0, 1061.0, 508.0)	# our root: the stock keyboard pane is moved / sized to this rect
Y_TITLE_R = (245.33, 182.67, 520.0, 34.67)
Y_TAB_Y = 233.33
Y_TAB_H = 24.0
Y_TABS = ((200.0, 113.33, 'l', Y_TAB1), (315.33, 113.33, 'mid', Y_TAB), (430.67, 113.33, 'mid', Y_TAB), (546.0, 113.33, 'r', Y_TAB))
Y_BTNS = ((882.67, 126.67, 'l', Y_TAB, 'LOAD KEYS', 'load'), (1011.33, 126.67, 'mid', Y_TAB, 'SAVE KEYS', 'save'),
	(1140.0, 113.33, 'r', Y_ORANGE, 'DEFAULT', 'default'))
# B3 list: no frame, plain header labels on black over segmented cells (mock B3-clickable.dc.html, 1280 x 720 mock px)
Y_HEADS = (('KEY 1', 254.0), ('KEY 2', 376.0), ('PAD', 498.0))	# ACTION is right-aligned to the row edge
Y_HEAD_Y = 264.0
Y_HEAD_H = 16.0
Y_HEAD_RPAD = 12.0
Y_HEAD_COL = '#7f7ab8'
Y_CELL_W = (118.0, 118.0, 104.0)	# KEY 1 / KEY 2 / PAD cell widths; the ACTION cell takes the rest
Y_CELL_GAP = 4.0
Y_CELL_TXT_PAD = 10.0		# mock key cell padding-left 10 (k3: was 12)
Y_LIST_BOT = 662.67	# tooltips stay above this (the scroll pills sit at 663)
Y_ARROWS = (1163.0, 1209.0, 44.0)	# up pill x, down pill x, width
Y_ARROW_Y = 663.0
Y_ARROW_H = 17.0
Y_K1 = '#9c98d4'
Y_K2 = '#8682d0'
Y_PADC = '#8b74e0'
Y_EMPTY = '#1d1a3a'
Y_EMPTY_TXT = '#4f4b6e'
Y_ACTTXT = '#cfcbef'
Y_K1_HOT = '#b6b3e6'
Y_K2_HOT = '#a5a1e2'
Y_PAD_HOT = '#a08af0'
Y_EMPTY_HOT = '#2b2756'
Y_ROWS_X = 244.0
Y_ROWS_Y = 284.0
Y_ROWS_W = 1009.33
Y_ROW_H = 22.67
Y_PITCH = 24.67
Y_NVIS = 15
Y_PAD_IN = 6.0		# chips start this far into the PAD cell
Y_CHIP_H = 16.0
Y_CHIP_PADX = 6.67
Y_PCHIP_H = 17.0		# k3: the B3 mock chip() (B3-clickable.dc.html 1022-1032): pill / stick 17 high, padding 0 7, ABXY 18 round, LS / RS 40 wide, gap 3
Y_PCHIP_PADX = 7.0
Y_PCHIP_OUT_W = 40.0
Y_ROUND = 18.0
Y_CHIP_GAP = 3.0
Y_TRI_BOX = 7.0		# k3: mock arrow 7 x 5.5 (left / right 5.5 x 7)
Y_TRI_W = 6.67		# arrow glyph box (the sheet triangle fills its width, 0.7 of its height); left/right are the same turned
Y_TRI_H = 5.33
# arrows are rendered sheet art (never bars): up / down = the kit pieces sb_arrow_up / sb_arrow_dn; left / right = the same
# sheet rect as pictures turned with the stock SetIconLocation ROTATE flags (stock Icons/LCARS_1440.py 3020-3023: ROTATE_90
# turns the art clockwise, so the up arrow turned 90 points right)
Y_GLYPH_SHEET = 'Data/Icons/BCLcars/lcars_sheet1.tga'
Y_GLYPH_SRC = (482.0, 2.0, 20.0, 20.0)		# PIECES['sb_arrow_up'] (sheet 1)
Y_GLYPH_ROT = (('r', 'ROTATE_90'), ('l', 'ROTATE_270'))
Y_SLOT_SEC = 'ControlsNX'		# options.cfg heading of the page's slot order (k1)
Y_MAX_KEYS = 3		# keys per action the engine keeps (ControllerNX b8 SetMaxBoundKeys(3)): KEY 1 + KEY 2 + PAD
Y_SLOT_LABEL = {0: 'KEY 1', 1: 'KEY 2', 2: 'PAD', -1: 'ACTION'}
# the B3 frame's readout divider (BCQoLConfigure BuildFrame -> kit B3FrameBuild): drawn over this page, hidden while it is up
Y_FRAME_DIVX = 914.0
Y_MARK_X = 222.0
Y_MARK_D = 17.33
Y_TIP_W = 426.67
Y_HINT_PAD = 13.33
# text: faces from the BCLcars font table nearest to the mock sizes
Y_F_TITLE = ('Antonio600LS04', 32.0)
Y_F_TAB = ('Antonio500LS08', 15.0)		# mock 15 / 500 ls 1.5 (k3: was 600LS05)
Y_F_HEAD = ('Antonio600LS16', 12.0)
Y_F_CHIP = ('Antonio500LS06', 15.0)		# mock key cell 15 / 500 ls 1 (k3: was 600LS06 13.5)
Y_F_ACT = ('Antonio500LS03', 16.0)
Y_F_PAD = ('Antonio700LS06', 12.0)		# mock chip 12 / 700 (k3: was 600LS06 10.5)
Y_F_ROUND = ('Antonio700LS08', 13.0)		# mock A/B/X/Y 13 / 700
Y_F_PLUS = ('Antonio700LS06', 12.0)
Y_F_HINT = ('Antonio500LS08', 12.0)
Y_F_MARK = ('Antonio700LS08', 13.0)
Y_F_TIP1 = ('Antonio600LS14', 12.0)
Y_F_TIP2 = ('Antonio500LS04', 15.0)
Y_F_TIP3 = ('Antonio500LS05', 12.5)
Y_F_POP = ('Antonio600LS06', 14.0)
# Antonio sits low in its cell: text is placed so its CAP height is centred in the box (cap height = Y_CAP x size).
# GUESS until the first pixel check (0.72 = Antonio's cap height as a fraction of the size, estimated).
Y_CAP = 0.72

Y_TABNAMES = ('General', 'Menu', 'Ship', 'Camera')
Y_TABLABELS = ('MISC.', 'MENU', 'SHIP', 'CAMERA')
Y_SHOWFUNCS = ('ShowGeneralKeyboardControls', 'ShowMenuControls', 'ShowShipControls', 'ShowCameraControls')

# the stock row lists (KeyboardConfig.py ShowGeneralKeyboardControls / ShowMenuControls / ShowShipControls / ShowCameraControls, same order)
Y_ROWS_GENERAL = ('ET_INPUT_TOGGLE_BRIDGE_AND_TACTICAL', 'ET_INPUT_TOGGLE_MAP_MODE', 'ET_INPUT_TOGGLE_CINEMATIC_MODE',
	'ET_INPUT_PRINT_SCREEN', 'ET_INPUT_TOGGLE_PICK_FIRE', 'ET_OTHER_BEAM_TOGGLE_CLICKED', 'ET_OTHER_CLOAK_TOGGLE_CLICKED',
	'ET_INPUT_TOGGLE_SCORE_WINDOW', 'ET_INPUT_TOGGLE_CHAT_WINDOW', 'ET_INPUT_TOGGLE_TEAM_CHAT_WINDOW',
	'ET_INPUT_TALK_TO_HELM', 'ET_INPUT_TALK_TO_TACTICAL', 'ET_INPUT_TALK_TO_XO', 'ET_INPUT_TALK_TO_SCIENCE',
	'ET_INPUT_TALK_TO_ENGINEERING', 'ET_INPUT_TALK_TO_GUEST', 'ET_INPUT_SKIP_EVENTS',
	'ET_SET_ALERT_LEVEL_GREEN', 'ET_SET_ALERT_LEVEL_YELLOW', 'ET_SET_ALERT_LEVEL_RED', 'ET_INPUT_INTERCEPT',
	'ET_INPUT_CLEAR_TARGET', 'ET_INPUT_TARGET_NEXT', 'ET_INPUT_TARGET_PREV', 'ET_INPUT_TARGET_NEAREST',
	'ET_INPUT_TARGET_NEXT_ENEMY', 'ET_INPUT_TARGET_TARGETS_ATTACKER', 'ET_INPUT_TARGET_NEXT_NAVPOINT',
	'ET_INPUT_TARGET_NEXT_PLANET', 'ET_INPUT_VIEWSCREEN_TARGET', 'ET_INPUT_VIEWSCREEN_FORWARD',
	'ET_INPUT_VIEWSCREEN_LEFT', 'ET_INPUT_VIEWSCREEN_RIGHT', 'ET_INPUT_VIEWSCREEN_BACKWARD', 'ET_INPUT_VIEWSCREEN_UP',
	'ET_INPUT_VIEWSCREEN_DOWN')
Y_ROWS_MENU = ('ET_INPUT_SELECT_PREV', 'ET_INPUT_SELECT_NEXT', 'ET_INPUT_SELECT_OPTION', 'ET_INPUT_CLOSE_MENU',
	'ET_INPUT_SELECT_1', 'ET_INPUT_SELECT_2', 'ET_INPUT_SELECT_3', 'ET_INPUT_SELECT_4', 'ET_INPUT_SELECT_5',
	'ET_INPUT_SELECT_6', 'ET_INPUT_SELECT_7', 'ET_INPUT_SELECT_8', 'ET_INPUT_SELECT_9', 'ET_INPUT_TAB_FOCUS_CHANGE')
Y_ROWS_SHIP = ('ET_INPUT_TURN_UP', 'ET_INPUT_TURN_LEFT', 'ET_INPUT_TURN_DOWN', 'ET_INPUT_TURN_RIGHT',
	'ET_INPUT_ROLL_LEFT', 'ET_INPUT_ROLL_RIGHT', 'ET_INPUT_FIRE_PRIMARY', 'ET_INPUT_FIRE_SECONDARY',
	'ET_INPUT_FIRE_TERTIARY', 'ET_INPUT_SET_IMPULSE_R', 'ET_INPUT_SET_IMPULSE_0', 'ET_INPUT_SET_IMPULSE_1',
	'ET_INPUT_SET_IMPULSE_2', 'ET_INPUT_SET_IMPULSE_3', 'ET_INPUT_SET_IMPULSE_4', 'ET_INPUT_SET_IMPULSE_5',
	'ET_INPUT_SET_IMPULSE_6', 'ET_INPUT_SET_IMPULSE_7', 'ET_INPUT_SET_IMPULSE_8', 'ET_INPUT_SET_IMPULSE_9',
	'ET_INPUT_INCREASE_SPEED', 'ET_INPUT_DECREASE_SPEED', 'ET_INPUT_SELF_DESTRUCT')
Y_ROWS_CAMERA = ('ET_INPUT_CYCLE_CAMERA', 'ET_INPUT_REVERSE_CHASE', 'ET_INPUT_ALLOW_CAMERA_ROTATION',
	'ET_INPUT_ZOOM_TARGET', 'ET_INPUT_ZOOM_IN', 'ET_INPUT_ZOOM_OUT')
Y_BOOL_ROWS = ('ET_INPUT_ALLOW_CAMERA_ROTATION', 'ET_INPUT_ZOOM_TARGET', 'ET_INPUT_TURN_UP', 'ET_INPUT_TURN_LEFT',
	'ET_INPUT_TURN_DOWN', 'ET_INPUT_TURN_RIGHT', 'ET_INPUT_ROLL_LEFT', 'ET_INPUT_ROLL_RIGHT', 'ET_INPUT_FIRE_PRIMARY',
	'ET_INPUT_FIRE_SECONDARY', 'ET_INPUT_FIRE_TERTIARY')
Y_IMPULSE = {'R': -2.0 / 9.0, '0': 0, '1': 1.0 / 9.0, '2': 2.0 / 9.0, '3': 3.0 / 9.0, '4': 4.0 / 9.0, '5': 5.0 / 9.0,
	'6': 6.0 / 9.0, '7': 7.0 / 9.0, '8': 8.0 / 9.0, '9': 9.0 / 9.0}

# ControllerNX (controllernx/DESIGN.md "Key code / name table"): pad n = 0xE200 + n, LB layer 0xE220 + n, RB layer 0xE240 + n;
# the whole range 0xE200..0xE3FF is ControllerNX's
Y_PAD_LO = 0xE200
Y_PAD_HI = 0xE3FF
Y_PAD_PILLS = ('LB', 'RB', 'LT', 'RT', 'BACK', 'START', 'L3', 'R3')
Y_LIGHT_PILLS = ('LB', 'RB', 'LT', 'RT', 'BACK', 'START', 'L3', 'R3')	# k3: the mock: every pill but A/B/X/Y and LS/RS is light; the grey chips are the sticks / D-pad	# n 4..11
Y_PAD_DIRS = ('u', 'd', 'l', 'r')	# D-pad 12..15, LS 16..19, RS 20..23 (up, down, left, right)

# the characters a TGString decode tries (FindC folds case: lowercase first, the page shows capitals)
Y_CHARS = ' etaoinshrdlcumwfgypbvkxjzq0123456789.,\'-:;!?()"&/_+*=[]#@<>%$~^|{}`'

# saves pickle module globals: every global that holds engine objects, functions or lists of them is named here
NonSerializedObjects = ('g_pYHits', 'g_tYLay', 'g_oYL', 'g_lYCtl', 'g_lYAct', 'g_lYPend', 'g_lYRows', 'g_lYMarks',
	'g_lYHid', 'g_dYS', 'g_dYOrig', 'g_dYSpec', 'g_dYCap', 'g_dYKN', 'g_dYTW', 'g_tYKbWas', 'g_lYPopNames', 'g_dYOnce',
	'YSvc', '_YKeyProxy')
g_bYFailed = 0		# a build failed this session: the stock-in-LCARS page from now on
g_bYHooked = 0
g_iYRoot = None
g_iYKb = None		# the stock keyboard pane our root sits in
g_iYStatic = None
g_iYDyn = None
g_iYDim = None
g_iYTip = None
g_iYPop = None
g_iYWheelRoot = None
g_pYHits = None
g_tYLay = None
g_oYL = None
g_tYL = None
g_lYCtl = []
g_lYAct = []
g_lYPend = []
g_lYRows = []		# the drawn rows: dicts (btn, i, name, shapes / texts to repaint on hover, hidden outline / hint)
g_lYMarks = []		# the drawn conflict marks: dicts (btn, i)
g_lYHid = []		# ids we hid: [(id, cast)]
g_tYKbWas = None	# (pane id, left, top, w, h) of the stock keyboard pane before we moved it
g_dYS = {}
g_dYOrig = {}		# wrapped originals: 'place' (BCLcars._SPlaceKeyboard), 'refresh', 'newkey' (KeyboardConfig)
g_dYSpec = {}
g_dYCap = {}
g_dYKN = {}
g_dYTW = {}
g_dYOnce = {}
g_dYGlyph = {}		# 'l' / 'r' -> picture icon number (set again on every build)
g_lYPopNames = []
g_iYRedraw = 0
g_iYDynDirty = 0
g_fYDynT = 0.0
g_iYLayout = 0
g_sYSurf = 's'
g_bYPollSlow = 0

# ---- small helpers --------------------------------------------------------------------
def _YOn():
	return _SCfgInt('ControlsPage', 1) != 0 and _SCfgInt('Enabled', 1) != 0

def _YLcars():
	return sys.modules.get('BCLcars')

def _YKC():
	return sys.modules.get('MainMenu.KeyboardConfig')

def _YTorp():
	# BCQoLTorpedo, only when it has patched KeyboardConfig (its ITS rows are on the Ship page then)
	try:
		pKC = _YKC()
		if pKC is None or not getattr(pKC, '_BCQoL_TorpPatched', 0):
			return None
		return sys.modules.get('BCQoLTorpedo')
	except:
		return None

def _YIsIts(sName):
	m = _YTorp()
	if m is None:
		return 0
	try:
		return m.IsKeyAction(sName)
	except:
		return 0

def YRoot():
	return G.Get(g_iYRoot, 'TGPane')

def _YLive():
	return not g_bYFailed and g_iYRoot is not None and YRoot() is not None

def _YLogOn():
	try:
		m = sys.modules.get('BCQoLRuntime')
		if m is not None and hasattr(m, '_LogOn'):
			return m._LogOn()
	except:
		pass
	return 1

def _YOnce(sKey, s):
	if not g_dYOnce.has_key(sKey):
		g_dYOnce[sKey] = 1
		Log('controls (H4c): ' + s)

def _YCfgS(sSec, sKey, sDef):
	try:
		if App.g_kConfigMapping.HasValue(sSec, sKey):
			s = App.g_kConfigMapping.GetStringValue(sSec, sKey)
			if s is not None:
				return str(s)
	except:
		pass
	return sDef

def _YStr(k, nMax = 80):
	# a TGString as text: GetCString (stock KeyboardConfig calls it on a TGString, NewKeySelected line 800), else the FindC decode
	# BCLcars uses (ENGINE-GOTCHAS: "no TGString getter in this build").  The answer is logged once.
	if k is None:
		return ''
	if type(k) == type(''):
		return k
	try:
		s = k.GetCString()
		if type(s) == type(''):
			_YOnce('getc', 'TGString.GetCString works in this build')
			return s
	except:
		_YOnce('nogetc', 'TGString.GetCString unavailable (%s): FindC decode used' % str(sys.exc_value))
	return _YFindC(k, nMax)

def _YFindC(k, nMax):
	# grow a prefix that FindC finds at 0 (BCLcars _PNatName / BCQoLLcarsMP _XStrOfC); lowercase (FindC folds case)
	try:
		n = k.GetLength()
		s = ''
		while len(s) < n and len(s) < nMax:
			bHit = 0
			for c in Y_CHARS:
				if k.FindC(s + c) == 0:
					s = s + c
					bHit = 1
					break
			if not bHit:
				i = 128
				while i < 256 and not bHit:
					if k.FindC(s + chr(i)) == 0:
						s = s + chr(i)
						bHit = 1
					i = i + 1
			if not bHit:
				break
		return s
	except:
		LogErr('controls decode')
	return ''

def _YJoin(s):
	# display only: a modifier combo reads "SHIFT+M" (as the pad joins read "LB + A"), never "SHIFT M"; binds untouched
	for sMod in ('SHIFT', 'CTRL', 'ALT'):
		n = len(sMod)
		if s[:n + 1] == sMod + ' ' and len(s) > n + 1:
			return sMod + '+' + string.strip(s[n + 1:])
	return s

def _YFit(s, sFace, fSize, fW):
	# a key name trimmed to the cell (no spill into the next cell): characters off the end until it fits
	if fW <= 0.0:
		return s
	while len(s) > 1 and _YTW(sFace, fSize, s) > fW:
		s = s[:-1]
	return s

def _YTW(sFace, fSize, s):
	# TextWidth, cached (every chip is measured)
	t = (sFace, fSize, s)
	if g_dYTW.has_key(t):
		return g_dYTW[t]
	f = TextWidth(sFace, fSize, s, g_oYL)
	g_dYTW[t] = f
	return f

# ---- the rows: lists, stock lookups, captions, keys ---------------------------------------
def _YBucket():
	# MLeo's Key Foundation (Custom/Autoload/000MLeoKeyFoundation.py): mods such as Redistribute Shields and Advanced
	# Power Control add their keys here; stock KeyboardConfig appends them to each tab (GetSubsForPanel, enabled mutators only)
	try:
		m = sys.modules.get('Foundation')
		if m is not None:
			return getattr(m, 'g_kKeyBucket', None)
	except:
		pass
	return None

def _YModRows(iTab, lRows):
	# the Key Foundation rows of this tab after the built-in ones, as stock ShowXxxControls lists them
	b = _YBucket()
	if b is None:
		return lRows
	try:
		for Sub in b.GetSubsForPanel(Y_TABNAMES[iTab]):
			if Sub:
				s = Sub.GetEventName()
				if s not in lRows:
					lRows.append(s)
	except:
		_YOnce('modrows%d' % iTab, 'Key Foundation rows of %s not read (%s)' % (Y_TABNAMES[iTab], str(sys.exc_value)))
	return lRows

def _YIsMod(sName):
	b = _YBucket()
	if b is None:
		return 0
	try:
		return b.CheckString(sName)
	except:
		return 0

def _YRowsOf(iTab):
	return _YModRows(iTab, _YRowsBase(iTab))

def _YRowsBase(iTab):
	if iTab == 0:
		return list(Y_ROWS_GENERAL)
	if iTab == 1:
		return list(Y_ROWS_MENU)
	if iTab == 3:
		return list(Y_ROWS_CAMERA)
	m = _YTorp()
	if m is not None:
		try:
			l = m._KC_ShipRows()
			l.append('ET_INPUT_SELF_DESTRUCT')
			return l
		except:
			LogErr('controls ITS ship rows')
	return list(Y_ROWS_SHIP)

def _YSpec(sName):
	# ((event, kind, value) the stock GetKeyboardKeyText looks up, [(state, event, kind, value)] the stock NewKeySelected binds);
	# None for an ITS row or a name App does not have
	if g_dYSpec.has_key(sName):
		return g_dYSpec[sName]
	t = None
	try:
		t = _YSpecMake(sName)
	except:
		_YOnce('spec' + sName, 'no stock lookup for %s (%s)' % (sName, str(sys.exc_value)))
		t = None
	g_dYSpec[sName] = t
	return t

def _YSpecMake(sName):
	if _YIsIts(sName):
		return None
	if _YIsMod(sName):
		# stock GetKeyboardKeyText / NewKeySelected for a Key Foundation row: its own (event, kind, value), bound on key down
		b = _YBucket()
		f = (b.GetEventByString(sName), b.GetEventTypeByString(sName), b.GetEventTypeValByString(sName))
		return (f, [(App.TGKeyboardEvent.KS_KEYDOWN,) + f])
	KB = App.KeyboardBinding
	KE = App.TGKeyboardEvent
	INT = KB.GET_INT_EVENT
	FLT = KB.GET_FLOAT_EVENT
	BOOL = KB.GET_BOOL_EVENT
	EV = KB.GET_EVENT
	DN = KE.KS_KEYDOWN
	UP = KE.KS_KEYUP
	NORM = KE.KS_NORMAL
	if sName[:16] == 'ET_INPUT_SELECT_' and len(sName) == 17 and sName[16] in '123456789':
		f = (App.ET_INPUT_SELECT_X, INT, string.atoi(sName[16]))
		return (f, [(DN,) + f])
	if sName == 'ET_INPUT_SELECT_PREV':
		f = (App.ET_INPUT_SELECT_OPTION, INT, -1)
		return (f, [(DN,) + f])
	if sName == 'ET_INPUT_SELECT_NEXT':
		f = (App.ET_INPUT_SELECT_OPTION, INT, 1)
		return (f, [(DN,) + f])
	if sName == 'ET_INPUT_SELECT_OPTION':
		f = (App.ET_INPUT_SELECT_OPTION, INT, 0)
		return (f, [(DN, App.ET_INPUT_PRE_SELECT_OPTION, INT, 0), (UP,) + f])
	if sName == 'ET_INPUT_CLOSE_MENU':
		f = (App.ET_INPUT_CLOSE_MENU, INT, 0)
		return (f, [(DN,) + f])
	if sName[:21] == 'ET_INPUT_SET_IMPULSE_' and Y_IMPULSE.has_key(sName[21:]):
		f = (App.ET_INPUT_SET_IMPULSE, FLT, Y_IMPULSE[sName[21:]])
		return (f, [(DN,) + f])
	if sName[:19] == 'ET_SET_ALERT_LEVEL_':
		f = (App.ET_SET_ALERT_LEVEL, INT, getattr(App.CharacterClass, 'EST_ALERT_' + sName[19:]))
		return (f, [(DN,) + f])
	if sName == 'ET_INPUT_ZOOM_IN':
		f = (App.ET_INPUT_ZOOM, FLT, 0.25)
		return (f, [(NORM,) + f])
	if sName == 'ET_INPUT_ZOOM_OUT':
		f = (App.ET_INPUT_ZOOM, FLT, -0.25)
		return (f, [(NORM,) + f])
	if sName in Y_BOOL_ROWS:
		iET = getattr(App, sName)
		return ((iET, BOOL, 1), [(DN, iET, BOOL, 1), (UP, iET, BOOL, 0)])
	if sName == 'ET_INPUT_TOGGLE_CONSOLE':
		f = (App.ET_INPUT_TOGGLE_CONSOLE, EV, 0)
		return (f, [(NORM,) + f])
	if sName == 'ET_INPUT_PRINT_SCREEN':
		f = (App.ET_INPUT_PRINT_SCREEN, EV, 0)
		return (f, [(UP,) + f])
	if sName == 'ET_INPUT_TOGGLE_CHAT_WINDOW':
		f = (App.ET_INPUT_TOGGLE_CHAT_WINDOW, BOOL, 0)
		return (f, [(NORM,) + f])
	if sName == 'ET_INPUT_TOGGLE_TEAM_CHAT_WINDOW':
		f = (App.ET_INPUT_TOGGLE_CHAT_WINDOW, BOOL, 1)
		return (f, [(NORM,) + f])
	iET = getattr(App, sName)
	return ((iET, 0, 0), [(DN, iET, 0, 0)])

def _YClearList(lBind):
	# what stock ClearBinding clears: every (event, kind, value) the row binds
	l = []
	for b in lBind:
		t = (b[1], b[2], b[3])
		if t not in l:
			l.append(t)
	return l

def _YCaption(sName):
	if g_dYCap.has_key(sName):
		return g_dYCap[sName]
	s = ''
	m = _YTorp()
	if m is not None and _YIsIts(sName):
		try:
			s = str(m.CaptionOf(sName))
		except:
			s = ''
	elif _YIsMod(sName):
		# stock shows the Key Foundation entry's KeyName (KeyboardConfig line 573)
		try:
			s = str(_YBucket().GetByString(sName).GetKeyName())
		except:
			s = ''
	else:
		pDb = None
		try:
			pDb = App.g_kLocalizationManager.Load('data/TGL/Keyboard Mapping.TGL')
			s = _YStr(pDb.GetString(sName), 60)
		except:
			LogErr('controls caption ' + sName)
		if pDb is not None:
			try:
				App.g_kLocalizationManager.Unload(pDb)
			except:
				pass
	if not s:
		s = sName
	s = string.upper(s)
	g_dYCap[sName] = s
	return s

def _YKeys(sName):
	# the keys bound to the row now (the engine's live table, pending changes included); ITS rows: BCQoLTorpedo.KeyOf
	l = []
	try:
		if _YIsIts(sName):
			k = _YTorp().KeyOf(sName)
			if k:
				l.append(k)
			return l
		t = _YSpec(sName)
		if t is None:
			return l
		f = t[0]
		n = App.g_kKeyboardBinding.GetNumKeys(f[0], f[1], f[2])
		i = 0
		while i < n:
			u = App.g_kKeyboardBinding.FindKey(f[0], f[1], f[2], i)
			if u and u not in l:
				l.append(u)
			i = i + 1
	except:
		_YOnce('keys' + sName, 'keys of %s not read (%s)' % (sName, str(sys.exc_value)))
	return l

def _YIsPad(u):
	# ControllerNX's own test when it is in (codes 0xE200..0xE25F), else the old range
	m = sys.modules.get('BCQoLController')
	if m is not None and hasattr(m, 'IsPadKey'):
		try:
			return m.IsPadKey(u)
		except:
			pass
	return u >= Y_PAD_LO and u <= Y_PAD_HI

# Mouse 4 / 5 (B3 2.47, pad thread interface): engine keys registered the way stock KeyConfig registers the mouse
# buttons; the exe reads them only once scancode 0x170 is registered.  Registered at install and again after every
# KeyConfig.MapScancodes (which rebuilds the key table).  They bind into KEY 1 / KEY 2 only (not pad codes).
Y_MOUSE = ((0xE180, 0x170, 'MOUSE 4'), (0xE181, 0x171, 'MOUSE 5'))

def _YMouseReg():
	try:
		for t in Y_MOUSE:
			App.g_kInputManager.RegisterUnicodeKey(t[0], t[1], None, t[2])
		Log('controls (H4c): MOUSE 4 / MOUSE 5 registered (0xE180/0x170, 0xE181/0x171)')
	except:
		LogErr('controls mouse 4/5 register')

def _YMapScancodes(*args):
	r = apply(g_dYOrig['map'], args)
	_YMouseReg()
	return r

def _YWrapMap():
	try:
		import KeyConfig
		if hasattr(KeyConfig, '_BCQoL_MouseWrap'):
			return
		g_dYOrig['map'] = KeyConfig.MapScancodes
		KeyConfig.MapScancodes = _YMapScancodes
		KeyConfig._BCQoL_MouseWrap = 1
	except:
		LogErr('controls MapScancodes wrap')

def _YSplit(l):
	lK = []
	lP = []
	for u in l:
		if _YIsPad(u):
			lP.append(u)
		else:
			lK.append(u)
	return lK, lP

def _YKeyName(u):
	# printable keys as typed ('w'; a capital is a Shift combo: SHIFT+X), else the stock row naming (BCQoLTorpedo.KeyNameOfCode:
	# "L Button", "Num 2", "PG UP"), else the engine's own name (GetDisplayStringFromUnicode), else KEY n
	if g_dYKN.has_key(u):
		return g_dYKN[u]
	s = ''
	if u >= 65 and u <= 90:
		s = 'SHIFT+' + chr(u)
	elif u == 32:
		s = 'SPACE'
	elif u > 32 and u < 127:
		s = chr(u)
	if not s:
		try:
			m = sys.modules.get('BCQoLTorpedo')
			if m is not None:
				s = str(m.KeyNameOfCode(u))
				if s[:4] == 'KEY ':
					s = ''
		except:
			s = ''
	if not s:
		try:
			k = App.g_kInputManager.GetDisplayStringFromUnicode(u)
			s = string.upper(_YStr(k, 30))
		except:
			_YOnce('dispname', 'GetDisplayStringFromUnicode failed (%s)' % str(sys.exc_value))
			s = ''
	if not s:
		s = 'KEY %d' % u
	s = _YJoin(s)
	g_dYKN[u] = s
	return s

def _YReadAll():
	# every row's keys (all four tabs) and the key -> rows map for the conflict marks
	dKeys = {}
	dMap = {}
	dSlots = {}
	iTab = 0
	while iTab < 4:
		for s in _YRowsOf(iTab):
			l = _YKeys(s)
			dKeys[s] = l
			t = _YSlotsOf(l, _YCfgS(Y_SLOT_SEC, s, ''))
			dSlots[s] = t
			for c in _YConfCodes(s, _YSlotKeys(t)):
				lR = dMap.get(c)
				if lR is None:
					lR = []
					dMap[c] = lR
				if (iTab, s) not in lR:
					lR.append((iTab, s))
		iTab = iTab + 1
	g_dYS['keys'] = dKeys
	g_dYS['map'] = dMap
	g_dYS['slots'] = dSlots

# ---- slots (k1): the page's own KEY 1 / KEY 2 / PAD order -----------------------------------------
def _YSlotParse(s):
	# '<key1>,<key2>,<pad>' -> [k1, k2, pad] ints (0 = empty); anything unreadable is 0
	l = [0, 0, 0]
	i = 0
	for x in string.split(s, ','):
		if i < 3:
			try:
				l[i] = string.atoi(string.strip(x))
			except:
				l[i] = 0
		i = i + 1
	return l

def _YSlotsOf(lKeys, sSaved):
	# (k1, k2, [pad keys]) for the keys bound now (FindKey order = newest first) and the saved order.  A saved key that is
	# no longer bound (or of the wrong kind) is dropped; a bound key not in the saved order fills the first empty slot of
	# its kind, oldest first.  Keyboard keys past two are not shown (and not unbound until the row is set).
	lK, lP = _YSplit(lKeys)
	lK.reverse()
	lP.reverse()
	lS = _YSlotParse(sSaved)
	k1 = 0
	k2 = 0
	if lS[0] and lS[0] in lK:
		k1 = lS[0]
	if lS[1] and lS[1] in lK and lS[1] != k1:
		k2 = lS[1]
	for c in lK:
		if c != k1 and c != k2:
			if not k1:
				k1 = c
			elif not k2:
				k2 = c
	lPad = []
	if lS[2] and lS[2] in lP:
		lPad.append(lS[2])
	for c in lP:
		if c not in lPad:
			lPad.append(c)
	return (k1, k2, lPad)

def _YSlotKeys(t):
	# the keyboard keys of a slot tuple, KEY 1 first
	l = []
	for c in (t[0], t[1]):
		if c:
			l.append(c)
	return l

def _YSlotStr(t):
	p = 0
	if t[2]:
		p = t[2][0]
	return '%d,%d,%d' % (t[0], t[1], p)

def _YSlotsNow(sName):
	# the row's slots from the engine table now (not the cached read)
	return _YSlotsOf(_YKeys(sName), _YCfgS(Y_SLOT_SEC, sName, ''))

def _YSlotsFromList(l):
	# a saved layout row -> slots: '<k1>,<k2>,<pads...>' (0 = empty slot); an older layout row (keys in FindKey order, no
	# zeros) keeps its keyboard keys in order and its pad keys in PAD
	k1 = 0
	k2 = 0
	lPad = []
	lRest = []
	# an older row has a pad key in the first two places: its keyboard keys then fill KEY 1 / KEY 2 in their order
	bOld = 0
	for c in l[:2]:
		if c and _YIsPad(c):
			bOld = 1
	i = 0
	for c in l:
		if bOld:
			i = 2
		if c:
			if _YIsPad(c):
				if c not in lPad:
					lPad.append(c)
			elif i == 0 and not k1:
				k1 = c
			elif i == 1 and not k2 and c != k1:
				k2 = c
			elif c != k1 and c != k2 and c not in lRest:
				lRest.append(c)
		i = i + 1
	for c in lRest:
		if not k1:
			k1 = c
		elif not k2 and c != k1:
			k2 = c
	return (k1, k2, lPad)

def _YPadWithLayers(u):
	# a new PAD key with ControllerNX's LB / RB layer copies when it mirrors that key (sticks / triggers keep working while a
	# layer is held: BCQoLController LAYER_MIRROR / PAD_LAYERS, read only); they are bound first, so they go first on a drop
	l = [u]
	m = sys.modules.get('BCQoLController')
	try:
		if m is not None and hasattr(m, 'LAYER_MIRROR') and hasattr(m, 'PAD_LAYERS') and hasattr(m, 'PAD_WC0'):
			n = u - m.PAD_WC0
			if n in m.LAYER_MIRROR:
				for t in m.PAD_LAYERS:
					l.append(t[1] + n)
	except:
		pass
	return l

def _YApplySlots(sName, t):
	# the row gets exactly these slots, least important first (layer copies, PAD, KEY 2, KEY 1): the engine keeps the newest
	# and drops the oldest past its maximum, so a drop never takes KEY 1 / KEY 2 / PAD.  The order is saved ([ControlsNX]).
	k1, k2, lPad = t
	# k2: the extra pad keys (LB / RB layer copies) all or none - only when every one of them fits beside the main keys,
	# else the engine would drop some of them (oldest first) and keep the rest
	n = len(lPad[:1])
	for c in (k1, k2):
		if c:
			n = n + 1
	l = []
	if Y_MAX_KEYS - n >= len(lPad[1:]):
		for c in lPad[1:]:
			l.append(c)
	else:
		lPad = lPad[:1]
		t = (k1, k2, lPad)
	for c in (lPad[:1] + [k2, k1]):
		if c:
			l.append(c)
	_YApplyRow(sName, l)
	try:
		App.g_kConfigMapping.SetStringValue(Y_SLOT_SEC, sName, _YSlotStr(t))
	except:
		LogErr('controls slot save ' + sName)

def _YSlotPut(t, iSlot, u):
	# slots after binding key u into iSlot (-1 = the action cell: the first empty slot of u's kind); None = refused (a pad
	# key in a KEY cell or a keyboard key in the PAD cell: the row is put back as it was).  The other slots never change.
	k1, k2, lPad = t[0], t[1], list(t[2])
	bPad = _YIsPad(u)
	if iSlot < 0:
		if bPad:
			iSlot = 2
		elif not k1:
			iSlot = 0
		elif not k2:
			iSlot = 1
		else:
			iSlot = 0
	if bPad != (iSlot == 2):
		return None
	if iSlot == 2:
		return (k1, k2, _YPadWithLayers(u))
	if k1 == u:
		k1 = 0
	if k2 == u:
		k2 = 0
	if iSlot == 0:
		k1 = u
	else:
		k2 = u
	return (k1, k2, lPad)

def _YSlotClear(t, iSlot):
	# the modal's Clear Keys: the clicked slot only (the action cell clears the row, as stock)
	if iSlot == 0:
		return (0, t[1], t[2])
	if iSlot == 1:
		return (t[0], 0, t[2])
	if iSlot == 2:
		return (t[0], t[1], [])
	return (0, 0, [])

def _YSlotAssign(sName, iSlot, tBefore, lBefore, iU):
	# after the stock NewKeySelected bound the key: the new key goes into the clicked slot, the row is set to its slots
	lNew = []
	for u in _YKeys(sName):
		if u not in lBefore:
			lNew.append(u)
	u = iU
	if lNew:
		u = lNew[0]
	if not lNew and u not in _YKeys(sName):
		# k2: the chain bound nothing (the runtime's Wine Num Lock key-up filter, BCQoLTorpedo's lock-key skip, any swallowed
		# key): only a key the engine really holds now goes into a slot
		return
	t = _YSlotPut(tBefore, iSlot, u)
	if t is None:
		Log('controls (H4c): %s: %s does not go in the %s cell, row kept' % (sName, _YKeyName(u), Y_SLOT_LABEL.get(iSlot, str(iSlot))))
		t = tBefore
	_YApplySlots(sName, t)
	Log('controls (H4c): %s slots %s (clicked %d, key %d)' % (sName, _YSlotStr(t), iSlot, u))
	g_dYS['kdirty'] = 1
	g_dYS['persist'] = 1
	_YDyn()

def _YConfCodes(sName, lK):
	# the keyboard codes a row answers to: an ITS row folds capitals (BCQoLTorpedo._KA_Norm), so it answers to both cases
	l = []
	for c in lK:
		if c not in l:
			l.append(c)
		if _YIsIts(sName) and c >= 97 and c <= 122 and (c - 32) not in l:
			l.append(c - 32)
	return l

def _YConflict(sName):
	# (key code, other tab, other row, number of other rows) for the first KEY 1 / KEY 2 that another row also uses; None when none.
	# A warning only: nothing is blocked or cleared (user rule).
	lK = _YSlotKeys(g_dYS.get('slots', {}).get(sName, (0, 0, [])))
	for c in _YConfCodes(sName, lK):
		lOther = []
		for t in g_dYS['map'].get(c, []):
			if t[1] != sName:
				lOther.append(t)
		if lOther:
			cShow = c
			if c not in lK and (c + 32) in lK:
				cShow = c + 32
			return (cShow, lOther[0][0], lOther[0][1], len(lOther))
	return None

# ---- install --------------------------------------------------------------------------
def _YSaveNames():
	# the runtime copies every BCLcars global into this module by reference: each one that is not ours goes into NonSerializedObjects
	global NonSerializedObjects
	try:
		d = {}
		for s in NonSerializedObjects:
			d[s] = 1
		l = []
		for s in globals().keys():
			if s[:2] != '__' and not d.has_key(s) and s not in g_lYOwn:
				l.append(s)
		if l:
			l.sort()
			NonSerializedObjects = NonSerializedObjects + tuple(l)
			if _YLogOn():
				Log('controls (H4c): %d foreign global(s) added to NonSerializedObjects' % len(l))
	except:
		LogErr('controls save names')

def YInstall():
	# called by BCQoLRuntime once BCLcars and MainMenu.KeyboardConfig are loaded.  1 = hooked.
	global g_bYHooked
	try:
		if g_bYHooked:
			return 1
		_YSaveNames()
		if not _YOn():
			Log('controls (H4c): off by key ([Configure LCARS] ControlsPage 0 or Enabled 0), stock page kept')
			g_bYHooked = 1
			return 0
		pL = _YLcars()
		if pL is None:
			return 0
		d = pL.__dict__
		f = d.get('_SPlaceKeyboard')
		if f is None:
			Log('controls (H4c): BCLcars has no _SPlaceKeyboard, stock page kept')
			g_bYHooked = 1
			return 0
		if f is not _YPlaceKeyboard:
			g_dYOrig['place'] = f
			d['_SPlaceKeyboard'] = _YPlaceKeyboard
		_YWrapKC()
		_YMouseReg()
		_YWrapMap()
		g_bYHooked = 1
		Log('controls (H4c): installed (BCLcars _SPlaceKeyboard wrapped by name)')
		return 1
	except:
		LogErr('YInstall')
	return 0

def _YWrapKC():
	# KeyboardConfig.RefreshCurrentButtons (after every bind / clear) and NewKeySelected (Shift combos); on top of whatever is there
	# (the runtime's Num Lock filter, BCQoLTorpedo's wrapper): the chain stays whole.  Once per module object.
	pKC = _YKC()
	if pKC is None or hasattr(pKC, '_BCQoL_KeysWrap'):
		return
	try:
		g_dYOrig['refresh'] = pKC.RefreshCurrentButtons
		pKC.RefreshCurrentButtons = _YRefresh
		g_dYOrig['newkey'] = pKC.NewKeySelected
		pKC.NewKeySelected = _YNewKey
		pKC._BCQoL_KeysWrap = 1
		Log('controls (H4c): KeyboardConfig RefreshCurrentButtons / NewKeySelected wrapped')
	except:
		LogErr('controls wrap KeyboardConfig')
	# k1: the modal's Clear Keys (ET_CLEAR_BINDINGS -> "MainMenu.KeyboardConfig.ClearBinding", looked up by name) clears the
	# clicked slot only
	try:
		if not hasattr(pKC, '_BCQoL_KeysClear') and hasattr(pKC, 'ClearBinding'):
			g_dYOrig['clear'] = pKC.ClearBinding
			pKC.ClearBinding = _YClearKeys
			pKC._BCQoL_KeysClear = 1
	except:
		LogErr('controls wrap ClearBinding')

def _YRefresh():
	r = None
	f = g_dYOrig.get('refresh')
	if f is not None:
		r = f()
	try:
		if _YLive():
			g_dYS['kdirty'] = 1
			g_dYS['persist'] = 1
			_YClearBind('refresh')
			_YDyn()
	except:
		LogErr('controls refresh')
	return r

class _YKeyProxy:
	# the key-down of a capital letter handed on as the key-up the bind chain waits for (it only calls these three)
	def __init__(self, pEvent, iU):
		self.pEvent = pEvent
		self.iU = iU
	def GetUnicode(self):
		return self.iU
	def GetKeyState(self):
		return App.TGKeyboardEvent.KS_KEYUP
	def SetHandled(self):
		self.pEvent.SetHandled()
	def EventHandled(self):
		return self.pEvent.EventHandled()

def _YBindsNow(p):
	# the stock NewKeySelected binds on this event (its own test: a unicode and a key-up)
	# k2: never the Num Lock key-up Wine sends with Shift (BCQoLRuntime _KbNewKeySelected swallows it)
	try:
		u = p.GetUnicode()
		if u == getattr(App, 'WC_NUMLOCK', 57360):
			return 0
		return u and p.GetKeyState() == App.TGKeyboardEvent.KS_KEYUP
	except:
		return 0

def _YNewKey(pEvent):
	# Shift combos, then the k1 slots: the row's slots before the stock bind, the new key into the clicked slot after it
	f = g_dYOrig.get('newkey')
	p = pEvent
	tBefore = None
	lBefore = []
	sName = None
	iSlot = -1
	try:
		if _YLive():
			iSt = pEvent.GetKeyState()
			iU = pEvent.GetUnicode()
			if g_dYS.get('nlog', 0) < 12 and _YLogOn():
				g_dYS['nlog'] = g_dYS.get('nlog', 0) + 1
				Log('controls (H4c): bind modal key state %d unicode %d' % (iSt, iU))
			if iSt == App.TGKeyboardEvent.KS_KEYDOWN and iU >= 65 and iU <= 90:
				Log('controls (H4c): Shift combo: %s bound on its key-down' % _YKeyName(iU))
				p = _YKeyProxy(pEvent, iU)
			sName = g_dYS.get('bindname')
			iSlot = g_dYS.get('bindslot', -1)
			if sName is not None and not _YIsIts(sName) and _YBindsNow(p):
				lBefore = _YKeys(sName)
				tBefore = _YSlotsOf(lBefore, _YCfgS(Y_SLOT_SEC, sName, ''))
	except:
		LogErr('controls new key')
	r = f(p)
	if tBefore is not None:
		try:
			_YSlotAssign(sName, iSlot, tBefore, lBefore, p.GetUnicode())
		except:
			LogErr('controls slot assign')
	return r

def _YClearKeys(pObject, pEvent):
	# stock ClearBinding clears every key of the row; the slots that were not clicked are put back
	tBefore = None
	sName = None
	iSlot = -1
	try:
		if _YLive():
			sName = g_dYS.get('bindname')
			iSlot = g_dYS.get('bindslot', -1)
			if sName is not None and not _YIsIts(sName):
				tBefore = _YSlotsNow(sName)
	except:
		LogErr('controls clear keys')
	r = g_dYOrig['clear'](pObject, pEvent)
	if tBefore is not None:
		try:
			t = _YSlotClear(tBefore, iSlot)
			_YApplySlots(sName, t)
			Log('controls (H4c): %s cleared slot %d, slots %s' % (sName, iSlot, _YSlotStr(t)))
			g_dYS['kdirty'] = 1
			g_dYS['persist'] = 1
			_YDyn()
		except:
			LogErr('controls slot clear')
	return r

# colour scheme roles (2.47 rule: no hard-coded colours): each Y_ colour above is only the LcarsNX default; the page
# reads the scheme's token for it at every build. Hover shades are the piece's own colour brightened (no literal).
Y_ROLES = (('Y_FRAME', 'frame'), ('Y_TAB1', 'btn'), ('Y_TAB', 'tb'), ('Y_ORANGE', 'armed'), ('Y_F2', 'frame2'),
	('Y_INK', 'ink'), ('Y_TITLE', 'cap'), ('Y_ROWTAB', 'cap'), ('Y_ROWBG', 'well'), ('Y_ROWHOT', 'hover'), ('Y_CHIP', 'gauge-off'),
	('Y_CHIPHOT', 'active'), ('Y_CHIPTXT', 'text'), ('Y_ACT', 'cap'), ('Y_WHITE', 'hilite'), ('Y_PADL', 'text-pad'),
	('Y_WARN', 'warn'), ('Y_STICK', 'pad-chip'), ('Y_HEAD_COL', 'dim'), ('Y_K1', 'frame2'), ('Y_K2', 'tb'), ('Y_PADC', 'cap'),
	('Y_EMPTY', 'well'), ('Y_EMPTY_TXT', 'dis-ink'), ('Y_ACTTXT', 'text-name'), ('Y_ACTCELL', 'filler'), ('Y_BLACK', 'page'),
	('Y_POPBG', 'page3'))
Y_ACTCELL = '#2e2a5c'
Y_BLACK = '#000000'
Y_POPBG = '#0c0b20'
g_dYDef = {}

def _YHot(sHex):
	# a hover shade: the colour brightened 18 % (clamped)
	try:
		r = string.atoi(sHex[1:3], 16)
		g = string.atoi(sHex[3:5], 16)
		b = string.atoi(sHex[5:7], 16)
		l = []
		for v in (r, g, b):
			v = int(v * 1.18 + 0.5)
			if v > 255:
				v = 255
			l.append(v)
		return '#%02x%02x%02x' % (l[0], l[1], l[2])
	except:
		return sHex

def _YCols():
	# re-read every Y_ colour from the scheme (defaults = the LcarsNX values written above)
	global Y_K1_HOT, Y_K2_HOT, Y_PAD_HOT, Y_EMPTY_HOT, Y_TABS, Y_BTNS
	g = globals()
	if not g_dYDef:
		for t in Y_ROLES:
			g_dYDef[t[0]] = g[t[0]]
	try:
		import BCQoLTokens
		for t in Y_ROLES:
			s = BCQoLTokens.Get(t[1])
			if s == BCQoLTokens.MAGENTA:
				s = g_dYDef[t[0]]
			g[t[0]] = s
	except:
		for t in Y_ROLES:
			g[t[0]] = g_dYDef[t[0]]
	# the tab / button tuples carry their colours: rebuilt from the scheme too (they were fixed at import)
	Y_TABS = ((200.0, 113.33, 'l', Y_TAB1), (315.33, 113.33, 'mid', Y_TAB), (430.67, 113.33, 'mid', Y_TAB), (546.0, 113.33, 'r', Y_TAB))
	Y_BTNS = ((882.67, 126.67, 'l', Y_TAB, 'LOAD KEYS', 'load'), (1011.33, 126.67, 'mid', Y_TAB, 'SAVE KEYS', 'save'),
		(1140.0, 113.33, 'r', Y_ORANGE, 'DEFAULT', 'default'))
	Y_K1_HOT = _YHot(Y_K1)
	Y_K2_HOT = _YHot(Y_K2)
	Y_PAD_HOT = _YHot(Y_PADC)
	Y_EMPTY_HOT = _YHot(Y_EMPTY)

def _YPlaceKeyboard():
	# BCLcars._SPlaceKeyboard: the original places the stock page, then our page is built over it
	_YCols()
	r = None
	f = g_dYOrig.get('place')
	if f is not None:
		r = f()
	if g_bYFailed or not _YOn():
		return r
	try:
		if not _YDress():
			_YGiveUp('dress refused')
	except:
		LogErr('controls (H4c) dress')
		_YGiveUp('dress error')
	return r

def _YStockWin():
	# the stock key list window: the first child of the stock options pane (KeyboardConfig BuildKeyboardPane)
	try:
		pL = _YLcars()
		pOptions = pL._SOptions()
		if not Ok(pOptions):
			return None
		p = App.STStylizedWindow_Cast(pOptions.GetFirstChild())
		if Ok(p):
			return p
	except:
		LogErr('controls stock window')
	return None

def _YHide(p, sCast):
	if Ok(p) and p.IsVisible():
		p.SetNotVisible()
		g_lYHid.append((p.GetObjID(), sCast))

def _YDress():
	# 1 = our page is up; 0 = refused (logged), the caller restores the stock page
	global g_iYRoot, g_iYKb, g_tYL, g_tYKbWas, g_lYHid, g_dYS, g_iYWheelRoot
	pL = _YLcars()
	if pL is None or not pL.__dict__.get('g_bSKeyboard', 0):
		return 1		# the original did not place a keyboard page: nothing to do
	pConfigure = G.Get(pL.__dict__.get('g_idSConfigure'), 'TGPane')
	if pConfigure is None or pConfigure.GetNumChildren() < 2:
		return 1
	pKb = App.TGPane_Cast(pConfigure.GetNthChild(1))
	if not Ok(pKb):
		return 1
	pWin = _YStockWin()
	if pWin is None:
		Log('controls (H4c): no stock key list window, stock page kept')
		return 0
	if not LoadIcons():
		Log('controls (H4c): no icons, stock page kept')
		return 0
	L0 = Layout(0.0, 0.0)
	InstallFonts(L0)
	if not LoadFont(L0):
		Log('controls (H4c): no fonts, stock page kept')
		return 0
	_YWrapKC()
	pRoot = YRoot()
	bNew = not (pRoot is not None and g_iYKb == pKb.GetObjID())
	if bNew and pRoot is not None:
		Kill(pRoot)
		pRoot = None
	g_iYKb = pKb.GetObjID()
	g_tYKbWas = (g_iYKb, pKb.GetLeft(), pKb.GetTop(), pKb.GetWidth(), pKb.GetHeight())
	if bNew:
		g_lYHid = []		# same pane again: what we hid before stays on the list (it is not visible now, _YHide would skip it)
	# hidden, never deleted: the stock handlers still walk them
	n = pKb.GetNumChildren()
	i = 0
	while i < n:
		c = pKb.GetNthChild(i)
		if pRoot is None or c.GetObjID() != pRoot.GetObjID():
			q = App.TGPane_Cast(c)
			if Ok(q):
				_YHide(q, 'TGPane')
			else:
				q = G.UI(c.GetObjID())
				if q is not None:
					_YHide(q, '')
		i = i + 1
	_YHide(pWin, 'STStylizedWindow')
	# BCLcars' "CONTROLS / Stock game page" head in its page host: our page has its own title
	try:
		pHost = pL._SPageHost()
		if Ok(pHost):
			n = pHost.GetNumChildren()
			i = 0
			while i < n:
				q = G.UI(pHost.GetNthChild(i).GetObjID())
				if q is not None:
					_YHide(q, '')
				i = i + 1
	except:
		LogErr('controls hide head')
	# the stock keyboard pane covers our page rect (Layout clips every quad to each ancestor's rect)
	t = _WPx(L0, Y_PAGE)
	kC = App.NiPoint2(0, 0)
	pConfigure.GetScreenOffset(kC)
	pKb.SetPosition(t[0] / L0.W - kC.x, t[1] / L0.H - kC.y, 0)
	pKb.Resize(t[2] / L0.W, t[3] / L0.H, 0)
	if pRoot is None:
		pRoot = App.TGPane_Create(t[2] / L0.W, t[3] / L0.H)
		pKb.AddChild(pRoot, 0.0, 0.0, 0)
		g_iYRoot = pRoot.GetObjID()
		pRoot.AddPythonFuncHandlerForInstance(ET('KEYS_CLICK'), HN('_YOnClick'))
		g_dYS = _YNewState()
	else:
		pRoot.Resize(t[2] / L0.W, t[3] / L0.H, 0)
		pRoot.SetPosition(0.0, 0.0, 0)
	k = App.NiPoint2(0, 0)
	pRoot.GetScreenOffset(k)
	g_tYL = (k.x, k.y)
	Log('controls (H4c): root at %.1f,%.1f px (page rect %d,%d %dx%d px, configure at %.1f,%.1f px), %s' % (k.x * L0.W, k.y * L0.H,
		int(t[0]), int(t[1]), int(t[2]), int(t[3]), kC.x * L0.W, kC.y * L0.H, ['same root', 'new root'][bNew]))
	g_dYS['kdirty'] = 1
	_YBuild()
	pKb.Layout()
	pRoot.Layout()
	_YWheelReg()
	_YFrameRight()
	YSvc.Start()
	Log('controls (H4c): dressed (tab %s, %d stock objects hidden)' % (Y_TABLABELS[g_dYS['tab']], len(g_lYHid)))
	return 1

def _YFrameRight():
	# nothing of the frame drawn over the page: the B3 frame's readout divider (BCQoLConfigure BuildFrame -> B3FrameBuild,
	# mock 914,196 2x448: the stray line through LOAD KEYS and every row) joins the kit's right-column list g_lSRight (the
	# readout host is on it: "DEFAULT OFF" over DEFAULT), and the list is kept hidden while the page is up.  The kit shows
	# the list again when the keyboard page goes (_SRightVisible(1)); a frame rebuild makes a new divider, taken next tick.
	try:
		d = _YLcars().__dict__
		lR = d.get('g_lSRight')
		if lR is None:
			return
		for t in d.get('g_lB3FTargets', []):
			if t[1] == Y_FRAME_DIVX and t[0][0] not in lR:
				lR.append(t[0][0])
				_YOnce('div%d' % t[0][0], 'B3 frame divider %d hidden while the page is up' % t[0][0])
		for iID in lR:
			p = G.UI(iID)
			if Ok(p) and p.IsVisible():
				p.SetNotVisible()
	except:
		_YOnce('frright', 'frame right column not hidden (%s)' % str(sys.exc_value))

def _YNewState():
	iTab = 0
	try:
		s = _YKC().g_pcKeyboardConfigPane
		if s in Y_TABNAMES:
			iTab = list(Y_TABNAMES).index(s)
	except:
		iTab = 0
	return {'tab': iTab, 'off': {0: 0, 1: 0, 2: 0, 3: 0}, 'keys': {}, 'map': {}, 'kdirty': 1, 'persist': 0,
		'bindrow': -1, 'bindname': None, 'bindslot': -1, 'slots': {}, 'tip': -1, 'pop': None, 'note': '', 'modal': 0, 'dim': 0, 'nlog': 0}

def _YWheelReg():
	# BCWheel turns the wheel into ET_KEYBOARD WC_SCROLL_WHEEL_UP / DOWN; BCLcars takes it on its root (_PWheelReg): so do we, read only
	global g_iYWheelRoot
	try:
		pR = _YLcars().Root()
		if Ok(pR) and pR.GetObjID() != g_iYWheelRoot:
			pR.AddPythonFuncHandlerForInstance(App.ET_KEYBOARD, HN('_YOnWheel'))
			g_iYWheelRoot = pR.GetObjID()
	except:
		LogErr('controls wheel')

def _YGiveUp(sWhy):
	# undo: our root goes, the stock keyboard pane goes back where BCLcars put it, everything we hid is shown; stock page from now on
	global g_bYFailed, g_iYRoot
	g_bYFailed = 1
	try:
		p = YRoot()
		if p is not None:
			Kill(p)
		g_iYRoot = None
		if g_tYKbWas is not None:
			pKb = G.Get(g_tYKbWas[0], 'TGPane')
			if pKb is not None:
				pKb.SetPosition(g_tYKbWas[1], g_tYKbWas[2], 0)
				pKb.Resize(g_tYKbWas[3], g_tYKbWas[4], 0)
		for t in g_lYHid:
			q = None
			if t[1]:
				q = G.Get(t[0], t[1])
			else:
				q = G.UI(t[0])
			if q is not None:
				q.SetVisible()
		if g_tYKbWas is not None:
			pKb = G.Get(g_tYKbWas[0], 'TGPane')
			if pKb is not None:
				pKb.Layout()
		Log('controls (H4c): stock page restored (%s), stock page for the rest of the session' % sWhy)
	except:
		LogErr('controls give up')

# ---- drawing helpers (the BCQoLLcarsMP primitives, BCLcars builders underneath) ----------
# k3b: ink rows (top, bottom) below the top of the text cell of the labels' glyphs, measured once from the baked cells of
# Antonio500LS06 15 at the 1440 tier (cell 39 high); scaled by size x screen scale / 30 for any other size / tier.  A label of
# these characters only (lowercase, no caps / digits / spaces) is centred by its real ink box instead of the cap box.
Y_INKROWS = {'a': (12, 36), 'b': (9, 36), 'c': (12, 36), 'd': (9, 36), 'e': (12, 36), 'f': (8, 35), 'g': (12, 39), 'h': (9, 35), 'i': (8, 35), 'j': (8, 38), 'k': (9, 35), 'l': (9, 35), 'm': (12, 35), 'n': (12, 35), 'o': (12, 36), 'p': (12, 39), 'q': (12, 39), 'r': (13, 35), 's': (12, 36), 't': (9, 36), 'u': (13, 36), 'v': (13, 35), 'w': (13, 35), 'x': (13, 35), 'y': (13, 39), 'z': (13, 35), '[': (9, 37), ']': (9, 37), ';': (15, 37), "'": (9, 19), ',': (31, 39), '.': (32, 35), '/': (9, 35), '-': (22, 24), '=': (19, 27)}

def _YInkRows(s, fSize, L):
	# (ink top, ink bottom) in screen px for a label made only of Y_INKROWS characters, else None
	if not s:
		return None
	f = 1.0
	iT = 999
	iB = 0
	for c in s:
		t = Y_INKROWS.get(c)
		if t is None:
			return None
		if t[0] < iT:
			iT = t[0]
		if t[1] > iB:
			iB = t[1]
	f = fSize * L.s / 30.0
	return (int(iT * f + 0.5), int(iB * f + 0.5))

def _YCapRows(sFace, fSize, L):
	# (cap top row, baseline row) in screen px below the top of the text cell: the baked tier module's CAP_TOP / BASELINE
	# (k3: the old Y_CAP = 0.72 was a guess; Antonio's caps are ~0.87 of the size, so text sat ~2 px high at 1440p)
	_YTW(sFace, fSize, 'H')		# makes sure the font module is loaded
	try:
		sN = FontFor(sFace, fSize, L)[0]
		i = string.find(sN, '_T')
		iT = 0
		if i > 0:
			iT = string.atoi(sN[i + 2:])
		m = sys.modules.get(_WModName('Antonio%s_%s' % (sFace[7:10], _WSizeTag(fSize)), iT))
		if m is not None:
			return (float(m.CAP_TOP), float(m.BASELINE))
	except:
		LogErr('controls cap rows')
	f = fSize * L.s
	return (0.28 * f, 1.17 * f)

def _YText(parent, r, s, tF, sHex, sAlign = 'l', fPad = 0.0):
	# text with its CAP height centred in r, on whole pixels (a paragraph on a fractional pixel is filtered soft): the bar's
	# snapped rows, the baked cap rows of the face
	L = g_oYL
	sFace = tF[0]
	fSize = tF[1]
	cr = _YCapRows(sFace, fSize, L)
	y0 = int(L.by + r[1] * L.s + 0.5)
	y1 = int(L.by + (r[1] + r[3]) * L.s + 0.5)
	iTop = y0 + int((y1 - y0 - (cr[1] - cr[0])) / 2.0)
	y = (iTop - cr[0] - L.by) / L.s
	if sFace[7:10] == '500':
		tI = _YInkRows(s, fSize, L)
		if tI is not None:
			y = (y0 + int((y1 - y0 - (tI[1] - tI[0])) / 2.0) - tI[0] - L.by) / L.s
	if sAlign == 'r':
		x = r[0] + r[2] - fPad
	elif sAlign == 'c':
		x0 = int(L.bx + r[0] * L.s + 0.5)
		x1 = int(L.bx + (r[0] + r[2]) * L.s + 0.5)
		x = ((x0 + x1) / 2.0 - L.bx) / L.s
		if sFace[10:12] == 'LS':
			# the baked advance carries the letter spacing after the last glyph: shift the ink back by half of it
			x = x + string.atoi(sFace[12:14]) / 100.0 * fSize / 2.0
	else:
		x = r[0] + fPad
	return Text(L, parent, x, y, s, sFace, fSize, Col(sHex), sAlign)

def _YSolid(parent, r, sHex, fA = 1.0):
	return Solid(g_oYL, parent, r, Col(sHex, fA))

def _YShape(r, sEnd, sHex, pane = None):
	# the BCQoLLcarsMP _XShape: 'lr' = both round ends (two pill halves: a circle when w == h), 'l' / 'r' / 'mid' = _NPill
	L = g_oYL
	if pane is None:
		pane = g_tYLay[2]
	t = _WPx(L, r)
	if sEnd == 'lr':
		w1 = t[2] / 2
		p1 = _WSlicePx(L, pane, t[0], t[1], w1, t[3], 'tb_pill_l', Col(sHex))
		p2 = _WSlicePx(L, pane, t[0] + w1, t[1], t[2] - w1, t[3], 'tb_pill_r', Col(sHex))
		return ('s2', p1.GetObjID(), p2.GetObjID())
	if sEnd == 'mid':
		return ('i', Solid(L, pane, r, Col(sHex)).GetObjID())
	return _NPill(L, (None, None, pane), r, sEnd, sHex)

def _YPaint(tShape, sHex):
	_NPaint({'shape': tShape}, _WRGB(sHex))

def _YGlyphReg():
	# the left / right arrow pictures (sb_arrow_up's sheet rect turned with the stock ROTATE flags) in the kit's picture group;
	# set again on every build (a picture-group reload drops them; the numbers come from the kit's own counter)
	g_dYGlyph.clear()
	try:
		d = _YLcars().__dict__
		sGrp = d['_W_PICGROUP']
		g = d['_WGroup'](sGrp)
		if g is None:
			d['RegisterPicture']('keys_tri_u', Y_GLYPH_SHEET, Y_GLYPH_SRC[0], Y_GLYPH_SRC[1], Y_GLYPH_SRC[2], Y_GLYPH_SRC[3], 0)
			g = d['_WGroup'](sGrp)
		if g is None:
			_YOnce('glyphgrp', 'no picture group: left / right arrows not drawn')
			return
		hT = g.LoadIconTexture(Y_GLYPH_SHEET)
		for t in Y_GLYPH_ROT:
			sName = 'keys_tri_' + t[0]
			iN = d['_W_PICS'].get(sName)
			if iN is None:
				d['g_iWPicN'] = d['g_iWPicN'] + 1
				iN = d['g_iWPicN']
				d['_W_PICS'][sName] = iN
			g.SetIconLocation(iN, hT, Y_GLYPH_SRC[0], Y_GLYPH_SRC[1], Y_GLYPH_SRC[2], Y_GLYPH_SRC[3],
				getattr(App.TGIconGroup, t[1]), App.TGIconGroup.MIRROR_NONE)
			g_dYGlyph[t[0]] = iN
	except:
		LogErr('controls glyphs')

def _YGlyph(parent, cx, cy, sDir, sHex, fB = Y_TRI_W):
	# a rendered arrow (anti-aliased sheet art, tinted; never built from bars) in an fB x fB box centred on (cx, cy)
	L = g_oYL
	r = (cx - fB / 2.0, cy - fB / 2.0, fB, fB)
	try:
		if sDir == 'u':
			return Piece(L, parent, r, 'sb_arrow_up', Col(sHex))
		if sDir == 'd':
			return Piece(L, parent, r, 'sb_arrow_dn', Col(sHex))
		iN = g_dYGlyph.get(sDir)
		if iN is None:
			_YOnce('glyph' + sDir, 'no %s arrow picture: not drawn' % sDir)
			return None
		ic = App.TGIcon_Create(_W_PICGROUP, iN, App.NiColorA_WHITE)
		ic.SetColor(Col(sHex))
		t = _WPx(L, r)
		ic.Resize(t[2] / L.W, t[3] / L.H, 0)
		_WAdd(parent, ic, t[0] / L.W, t[1] / L.H)
		ic.Layout()
		return ic
	except:
		LogErr('controls glyph ' + sDir)
	return None

def _YHit(r, iData, pHits = None):
	# the BCQoLLcarsMP _XHit: an invisible STButton sending KEYS_CLICK (int) to our root
	L = g_oYL
	if pHits is None:
		pHits = g_pYHits
	t = _WPx(L, r)
	pEvent = App.TGIntEvent_Create()
	pEvent.SetEventType(ET('KEYS_CLICK'))
	pEvent.SetInt(iData)
	pEvent.SetDestination(YRoot())
	p = App.STButton_CreateW(App.TGString(''), pEvent, 0)
	pEvent.SetSource(p)
	for sFunc in ('SetUseEndCaps', 'SetUseUIHeight', 'SetChoosable'):
		try:
			getattr(p, sFunc)(0)
		except:
			pass
	p.Resize(t[2] / L.W, t[3] / L.H, 0)
	_TClearButton(p)
	for sFunc in ('SetMarkerNormalColor', 'SetMarkerHighlightedColor', 'SetMarkerSelectedColor'):
		try:
			getattr(p, sFunc)(_WClear())
		except:
			pass
	pHits.InsertChild(0, p, t[0] / L.W, t[1] / L.H)
	return p

def _YAct(sName, arg):
	g_lYAct.append((sName, arg))
	return len(g_lYAct) - 1

def _YCtl(r, sEnd, sHex, sLabel, sAct, arg, o = None):
	# the BCQoLLcarsMP _XCtl (clickable pill: hit, label, sheen, shape; hover / press / selected through the poll).  o keys: sel, dis
	if o is None:
		o = {}
	bDis = o.get('dis', 0)
	pH = _YHit(r, _YAct(sAct, arg))
	if bDis:
		try:
			pH.SetEnabled(0)
		except:
			LogErr('controls disable')
	pT = None
	if sLabel:
		pT = _YText(g_tYLay[0], r, sLabel, Y_F_TAB, CTOK['ink'], 'c', 0.0)
	pSh = None
	t = _WPx(g_oYL, r)
	sEnds = ''
	if sEnd == 'l' or sEnd == 'r' or sEnd == 'lr':
		sEnds = sEnd
	try:
		pSh = SheenPx(g_oYL, g_tYLay[1], t[0], t[1], t[2], t[3], 'seg', 'keys:' + sAct + str(len(g_lYCtl)), sEnds)
	except:
		LogErr('controls sheen')
	PressWatch(pH, 'keys:' + sAct + str(len(g_lYCtl)), pSh)
	tShape = _YShape(r, sEnd, sHex)
	d = {'btn': pH.GetObjID(), 'shapes': [tShape], 'texts': [], 'col': sHex, 'sel': o.get('sel', 0), 'dis': bDis,
		'state': None, 'cur': _WRGB(sHex), 'fade': None, 'name': sAct, 'surf': g_sYSurf}
	if pT is not None:
		d['texts'].append(pT.GetObjID())
	g_lYCtl.append(d)
	return d

def _YSurface(pParent, fW, fH):
	# a layer set: hits (front), text, sheen, shapes (BCQoLLcarsMP _XSurface)
	pPage = App.TGPane_Create(fW, fH)
	pParent.AddChild(pPage, 0.0, 0.0, 0)
	pHits = App.TGPane_Create(fW, fH)
	pPage.AddChild(pHits, 0.0, 0.0, 0)
	pTxt = App.TGPane_Create(fW, fH)
	pPage.AddChild(pTxt, 0.0, 0.0, 0)
	pShn = App.TGPane_Create(fW, fH)
	pPage.AddChild(pShn, 0.0, 0.0, 0)
	pShp = App.TGPane_Create(fW, fH)
	pPage.AddChild(pShp, 0.0, 0.0, 0)
	return pPage, pHits, (pTxt, pShn, pShp)

def _YFront(pRoot, p):
	# a pane in front of the page, behind the quit dim (the dim is child 0 when it exists)
	if G.Get(g_iYDim, 'TGPane') is not None:
		pRoot.InsertChild(1, p, 0.0, 0.0)
	else:
		pRoot.PrependChild(p, 0.0, 0.0, 0)

def _YRedraw():
	global g_iYRedraw
	g_iYRedraw = 1

def _YDyn():
	global g_iYDynDirty
	g_iYDynDirty = 1

# ---- the page -----------------------------------------------------------------------
def _YBuild():
	# everything: static (title, tabs, buttons, bay), dynamic (rows), the quit dim
	global g_iYStatic, g_iYDyn, g_iYDim, g_iYTip, g_iYPop, g_lYCtl, g_lYAct, g_lYRows, g_lYMarks
	global g_pYHits, g_tYLay, g_oYL, g_iYLayout, g_sYSurf
	pRoot = YRoot()
	if pRoot is None:
		return
	try:
		App.g_kFocusManager.RemoveAllObjectsUnder(pRoot)
	except:
		pass
	pRoot.KillChildren()
	g_iYStatic = None
	g_iYDyn = None
	g_iYDim = None
	g_iYTip = None
	g_iYPop = None
	g_dYS['tip'] = -1
	g_lYCtl = []
	g_lYAct = []
	g_lYRows = []
	g_lYMarks = []
	fW = pRoot.GetWidth()
	fH = pRoot.GetHeight()
	g_oYL = Layout(g_tYL[0], g_tYL[1])
	_YGlyphReg()
	pPage, pHits, lay = _YSurface(pRoot, fW, fH)
	g_iYStatic = pPage.GetObjID()
	g_pYHits = pHits
	g_tYLay = lay
	g_sYSurf = 's'
	_YStatic()
	pPage.Layout()
	pDyn, pHits2, lay2 = _YSurface(pRoot, fW, fH)
	g_iYDyn = pDyn.GetObjID()
	g_pYHits = pHits2
	g_tYLay = lay2
	g_sYSurf = 'd'
	_YDynDraw()
	pDyn.Layout()
	# the quit dim: in front of everything, shown only while a modal that is not our bind modal is up
	pDim = App.TGPane_Create(fW, fH)
	pRoot.PrependChild(pDim, 0.0, 0.0, 0)
	_YSolid(pDim, Y_PAGE, Y_BLACK, Y_DIM_A)
	pDim.Layout()
	pDim.SetNotVisible()
	g_iYDim = pDim.GetObjID()
	g_dYS['dim'] = 0
	if g_dYS.get('pop') is not None:
		_YPopShow()
	g_iYLayout = 3

def _YBuildDyn():
	# only the rows (scroll, keys changed): the static page and its hover states stay
	global g_iYDyn, g_pYHits, g_tYLay, g_oYL, g_lYCtl, g_lYRows, g_lYMarks, g_iYLayout, g_sYSurf
	pRoot = YRoot()
	if pRoot is None:
		return
	_YTipHide()
	pOld = G.Get(g_iYDyn, 'TGPane')
	if pOld is not None:
		Kill(pOld)
	l = []
	for d in g_lYCtl:
		if d['surf'] != 'd':
			l.append(d)
	g_lYCtl = l
	g_lYRows = []
	g_lYMarks = []
	g_oYL = Layout(g_tYL[0], g_tYL[1])
	pDyn, pHits2, lay2 = _YSurface(pRoot, pRoot.GetWidth(), pRoot.GetHeight())
	g_iYDyn = pDyn.GetObjID()
	g_pYHits = pHits2
	g_tYLay = lay2
	g_sYSurf = 'd'
	_YDynDraw()
	pDyn.Layout()
	g_iYLayout = 3

def _YStatic():
	lay = g_tYLay
	# title (no subtitle)
	_YText(lay[0], Y_TITLE_R, 'CONTROLS', Y_F_TITLE, Y_TITLE, 'l', 0.0)
	# tab chain: MISC. | MENU | SHIP | CAMERA (left cap on MISC., right cap on CAMERA), the selected one lit
	i = 0
	while i < 4:
		t = Y_TABS[i]
		_YCtl((t[0], Y_TAB_Y, t[1], Y_TAB_H), t[2], t[3], Y_TABLABELS[i], 'tab', i, {'sel': i == g_dYS['tab']})
		i = i + 1
	# LOAD KEYS (left cap) | SAVE KEYS | DEFAULT (orange, right cap); no filler between the groups
	for t in Y_BTNS:
		_YCtl((t[0], Y_TAB_Y, t[1], Y_TAB_H), t[2], t[3], t[4], t[5], 0, {'sel': g_dYS.get('pop') == t[5]})
	_YBay()

def _YCells(x, w):
	# pure geometry of one row: [(x, w)] for KEY 1, KEY 2, PAD, ACTION (4 px gaps, ACTION fills to x + w)
	l = []
	xc = x
	for fW in Y_CELL_W:
		l.append((xc, fW))
		xc = xc + fW + Y_CELL_GAP
	l.append((xc, x + w - xc))
	return l

def _YBay():
	# the header labels (plain, on black) and the up / down pill-cap pair; no frame.
	lay = g_tYLay
	for t in Y_HEADS:
		tw = _YTW(Y_F_HEAD[0], Y_F_HEAD[1], t[0])
		_YText(lay[0], (t[1], Y_HEAD_Y, tw + 4.0, Y_HEAD_H), t[0], Y_F_HEAD, Y_HEAD_COL, 'l', 0.0)
	_YText(lay[0], (Y_ROWS_X, Y_HEAD_Y, Y_ROWS_W, Y_HEAD_H), 'ACTION', Y_F_HEAD, Y_HEAD_COL, 'r', Y_HEAD_RPAD)
	xu = Y_ARROWS[0]
	xd = Y_ARROWS[1]
	wa = Y_ARROWS[2]
	yf = Y_ARROW_Y
	_YGlyph(lay[0], xu + wa / 2.0, yf + Y_ARROW_H / 2.0, 'u', Y_INK, 12.0)
	_YCtl((xu, yf, wa, Y_ARROW_H), 'l', Y_F2, '', 'up', 0)
	_YGlyph(lay[0], xd + wa / 2.0, yf + Y_ARROW_H / 2.0, 'd', Y_INK, 12.0)
	_YCtl((xd, yf, wa, Y_ARROW_H), 'r', Y_F2, '', 'dn', 0)

def _YDynDraw():
	if g_dYS.get('kdirty', 1):
		g_dYS['kdirty'] = 0
		_YReadAll()
	lRows = _YRowsOf(g_dYS['tab'])
	g_dYS['rows'] = lRows
	n = len(lRows)
	iOff = g_dYS['off'].get(g_dYS['tab'], 0)
	if iOff > n - Y_NVIS:
		iOff = n - Y_NVIS
	if iOff < 0:
		iOff = 0
	g_dYS['off'][g_dYS['tab']] = iOff
	i = 0
	while i < Y_NVIS and iOff + i < n:
		_YRow(i, iOff + i, lRows[iOff + i])
		i = i + 1

def _YDash(parent, r):
	# the em dash of an empty cell, drawn as a bar (the bitmap fonts have no dependable em dash glyph)
	# k3e: centred in the cell, like the key names and chips
	return _YSolid(parent, (r[0] + (r[2] - 10.0) / 2.0, r[1] + r[3] / 2.0 - 0.67, 10.0, 1.33), Y_EMPTY_TXT)

def _YRow(iVis, iRow, sName):
	# one row: a hit per cell (KEY 1 | KEY 2 | PAD | ACTION, each binds into its own slot), then the pad chips, then the four
	# segmented cells.  Z-ORDER: earlier = on top (_WAdd, W_EARLIER_ON_TOP), so the chips go into the shape layer BEFORE the
	# cells (drawn after, the cells covered them: the bare "LS" / "X" of 2.47 b3) and their arrows into the text layer.
	L = g_oYL
	lay = g_tYLay
	x = Y_ROWS_X
	y = Y_ROWS_Y + iVis * Y_PITCH
	w = Y_ROWS_W
	h = Y_ROW_H
	bHot = (iRow == g_dYS['bindrow'])
	lCell = _YCells(x, w)
	d = {'btn': None, 'btns': [], 'i': iRow, 'name': sName, 'hot': bHot, 'bg': [], 'chips': [], 'ctext': [], 'atext': None,
		'tab': None, 'show': []}
	i = 0
	while i < 4:
		c = lCell[i]
		iSlot = i
		if i == 3:
			iSlot = -1
		pH = _YHit((c[0], y, c[1], h), _YAct('cell', (iRow, iSlot)))
		PressWatch(pH, 'keys:row%d_%d' % (iRow, i), None)
		d['btns'].append(pH.GetObjID())
		i = i + 1
	d['btn'] = d['btns'][0]
	tS = g_dYS.get('slots', {}).get(sName)
	if tS is None:
		tS = _YSlotsOf(g_dYS['keys'].get(sName, []), '')
	lK = [tS[0], tS[1]]
	lP = tS[2]
	# PAD: chips (shape layer, before the cells), or a dim dash
	if lP:
		_YPadChips(lCell[2], y, h, lP)
	else:
		_YDash(lay[0], (lCell[2][0], y, lCell[2][1], h))
	# (normal, hot) colours per cell; an empty KEY 1 / KEY 2 / PAD is a dark cell with a dash
	lCol = [(Y_K1, Y_K1_HOT), (Y_K2, Y_K2_HOT), (Y_PADC, Y_PAD_HOT), (Y_ACTCELL, Y_ROWHOT)]
	if not lK[0]:
		lCol[0] = (Y_EMPTY, Y_EMPTY_HOT)
	if not lK[1]:
		lCol[1] = (Y_EMPTY, Y_EMPTY_HOT)
	if not lP:
		lCol[2] = (Y_EMPTY, Y_EMPTY_HOT)
	lEnd = ('l', 'mid', 'mid', 'r')
	i = 0
	while i < 4:
		c = lCell[i]
		sC = lCol[i][0]
		if bHot:
			sC = lCol[i][1]
		d['bg'].append((_YShape((c[0], y, c[1], h), lEnd[i], sC), lCol[i][0], lCol[i][1]))
		i = i + 1
	# KEY 1, KEY 2 text (ink on the cell; a dim dash when the slot is empty)
	j = 0
	while j < 2:
		rc = (lCell[j][0], y, lCell[j][1], h)
		if lK[j]:
			sK = _YFit(_YKeyName(lK[j]), Y_F_CHIP[0], Y_F_CHIP[1], rc[2] - 2.0 * Y_CELL_TXT_PAD)
			_YText(lay[0], rc, sK, Y_F_CHIP, Y_INK, 'c', 0.0)	# k3e: centred in the cell (owner 11-20: all button-list text middle AND centre)
		else:
			_YDash(lay[0], rc)
		j = j + 1
	# the action name, right-aligned in the last cell
	sAct = Y_ACTTXT
	if bHot:
		sAct = Y_WHITE
	fRP = Y_HEAD_RPAD
	if bHot:
		# the selected row: "CLICK TO REBIND" small at the right of the action cell, the action name left of it
		sHint = 'CLICK TO REBIND'
		_YText(lay[0], (lCell[3][0], y, lCell[3][1], h), sHint, Y_F_HINT, Y_F2, 'r', Y_HEAD_RPAD)
		fRP = Y_HEAD_RPAD + _YTW(Y_F_HINT[0], Y_F_HINT[1], sHint) + 12.0
	pA = _YText(lay[0], (lCell[3][0], y, lCell[3][1], h), _YCaption(sName), Y_F_ACT, sAct, 'r', fRP)
	d['atext'] = pA.GetObjID()
	g_lYRows.append(d)
	# the conflict mark in the black gap left of the row (warning only); a click rebinds the slot of the shared key
	tC = _YConflict(sName)
	if tC is not None:
		iS = 0
		if tC[0] != lK[0] and (tC[0] == lK[1] or tC[0] + 32 == lK[1]):
			iS = 1
		rm = (Y_MARK_X, y + (h - Y_MARK_D) / 2.0, Y_MARK_D, Y_MARK_D)
		pM = _YHit(rm, _YAct('cell', (iRow, iS)))
		_YText(lay[0], rm, '!', Y_F_MARK, Y_INK, 'c', 0.0)
		_YShape(rm, 'lr', Y_WARN)
		g_lYMarks.append({'btn': pM.GetObjID(), 'i': iRow, 'vis': iVis, 'conf': tC, 'name': sName})

def _YPx(f):
	# a mock length in whole screen px
	return int(f * g_oYL.s + 0.5)

def _YPadChips(tCell, y, h, lP):
	# k3: the chips of the PAD cell as ONE group centred in the cell, horizontally and vertically, on whole pixels (the Y chip
	# hugged the left edge).  tCell = (x, w) of the cell, y / h = the row.  Chips are dropped from the right while the group
	# does not fit (then it starts Y_PAD_IN from the left edge).
	L = g_oYL
	x0 = int(L.bx + tCell[0] * L.s + 0.5)
	x1 = int(L.bx + (tCell[0] + tCell[1]) * L.s + 0.5)
	y0 = int(L.by + y * L.s + 0.5)
	y1 = int(L.by + (y + h) * L.s + 0.5)
	# k3c: a bound chip is never hidden.  The group is fitted against the FULL cell width; if it is too wide the gaps, the '+'
	# and the pill padding shrink (squeeze 1, 2) and only then, as the last resort, chips are dropped from the right.
	global g_iYSq
	lU = lP
	i = 0
	while 1:
		g_iYSq = i
		iTot = 0
		for u in lP:
			if iTot:
				iTot = iTot + _YGapPx()
			iTot = iTot + _YPadPx(u)
		if iTot <= x1 - x0 or i >= 2:
			break
		i = i + 1
	if iTot > x1 - x0:
		# last resort: first the LB / RB layer copies of a pad key that is shown itself (same action, held layer), from the
		# right; then, only if it still does not fit, chips from the right
		lU = []
		for u in lP:
			lU.append(u)
		j = len(lU) - 1
		while j >= 0 and iTot > x1 - x0:
			c = lU[j]
			if int((c - Y_PAD_LO) / 32) and (Y_PAD_LO + (c - Y_PAD_LO) % 32) in lU:
				del lU[j]
				iTot = 0
				for u in lU:
					if iTot:
						iTot = iTot + _YGapPx()
					iTot = iTot + _YPadPx(u)
			j = j - 1
		lP2 = lU
		lU = []
		iTot = 0
		for u in lP2:
			iAdd = _YPadPx(u)
			if lU:
				iAdd = iAdd + _YGapPx()
			if iTot + iAdd > x1 - x0 and lU:
				break
			lU.append(u)
			iTot = iTot + iAdd
	l = g_dYS.get('padlast', [])
	l.append((lP, lU, g_iYSq))
	g_dYS['padlast'] = l[-64:]
	iX = x0 + int((x1 - x0 - iTot) / 2.0)
	if iX < x0:
		iX = x0
	bFirst = 1
	for u in lU:
		if not bFirst:
			iX = iX + _YGapPx()
		bFirst = 0
		iX = _YPadDraw(iX, y0, y1, u)
	g_iYSq = 0

def _YPadParts(u):
	# [(kind, n)] for a pad code: plain n, or the LB / RB layer chip followed by n
	i = u - Y_PAD_LO
	iLayer = int(i / 32)
	n = i % 32
	if iLayer == 1:
		return [('pill', 'LB'), ('plus', ''), ('n', n)]
	if iLayer == 2:
		return [('pill', 'RB'), ('plus', ''), ('n', n)]
	if iLayer == 0:
		return [('n', n)]
	return [('pill', 'P%X' % i)]

def _YChipOf(n):
	if n >= 0 and n <= 3:
		return ('round', n)
	if n >= 4 and n <= 11:
		return ('pill', Y_PAD_PILLS[n - 4])
	if n >= 12 and n <= 23:
		sL = ('D', 'LS', 'RS')[int((n - 12) / 4)]
		return ('out', sL, Y_PAD_DIRS[(n - 12) % 4])
	return ('pill', 'P%d' % n)

g_iYSq = 0		# k3c: chip squeeze level while a PAD cell is built: 0 = mock sizes, 1 = gap 1 px + narrow '+', 2 = gap 0, pill padding 3

def _YGapPx():
	if g_iYSq == 0:
		return _YPx(Y_CHIP_GAP)
	if g_iYSq == 1:
		return 2
	return 0

def _YPartPx(t):
	# a chip part's (width, height) in whole screen px (mock: ABXY 18 round; pill = text + 2 x 7, 17 high; LS / RS / D 40 x 17;
	# '+' 8 x 16)
	if t[0] == 'plus':
		if g_iYSq:
			return (_YPx(5.0), _YPx(16.0))
		return (_YPx(8.0), _YPx(16.0))
	if t[0] == 'n':
		t = _YChipOf(t[1])
	if t[0] == 'round':
		return (_YPx(Y_ROUND), _YPx(Y_ROUND))
	if t[0] == 'out':
		return (_YPx(Y_PCHIP_OUT_W), _YPx(Y_PCHIP_H))
	fPx = Y_PCHIP_PADX
	if g_iYSq > 1:
		fPx = 3.0
	return (_YPx(_YTW(Y_F_PAD[0], Y_F_PAD[1], t[1]) + 2.0 * fPx), _YPx(Y_PCHIP_H))

def _YPadPx(u):
	# the width of one pad code's chips in px (parts joined by the gap)
	i = 0
	for t in _YPadParts(u):
		if i:
			i = i + _YGapPx()
		i = i + _YPartPx(t)[0]
	return i

def _YMockRect(iX, iY, iW, iH):
	# a whole-pixel screen rect -> the mock rect that _WPx gives back exactly
	L = g_oYL
	return ((iX - L.bx) / L.s, (iY - L.by) / L.s, iW / L.s, iH / L.s)

def _YPadDraw(iX, y0, y1, u):
	# the parts of one pad code left to right from screen x iX, each centred in the row's rows y0..y1; returns the x after the
	# last.  Looks (the B3 mock chip()): A/B/X/Y round in the face colours; LS / RS / D grey chips, white label and arrow;
	# every other pill (LB RB LT RT BACK START L3 R3) light with ink text; '+' plain ink
	lay = g_tYLay
	iGap = _YGapPx()
	bFirst = 1
	for t in _YPadParts(u):
		if not bFirst:
			iX = iX + iGap
		bFirst = 0
		wh = _YPartPx(t)
		iW = wh[0]
		iH = wh[1]
		if t[0] == 'n':
			t = _YChipOf(t[1])
		if (y1 - y0 - iH) % 2:
			iH = iH + 1		# same parity as the row: equal margins above and below
		if t[0] == 'round':
			iW = iH
		iY = y0 + int((y1 - y0 - iH) / 2.0)
		r = _YMockRect(iX, iY, iW, iH)
		if t[0] == 'plus':
			_YText(lay[0], r, '+', Y_F_PLUS, Y_INK, 'c', 0.0)
		elif t[0] == 'round':
			_YText(lay[0], r, 'ABXY'[t[1]], Y_F_ROUND, Y_INK, 'c', 0.0)
			_YShape(r, 'lr', Y_ABXY[t[1]])
		elif t[0] == 'out':
			_YOutChip(r, t[1], t[2])
		elif t[1] in Y_LIGHT_PILLS or t[1][:1] == 'P':
			_YText(lay[0], r, t[1], Y_F_PAD, Y_INK, 'c', 0.0)
			_YShape(r, 'lr', Y_PADL)
		else:
			_YText(lay[0], r, t[1], Y_F_PAD, Y_WHITE, 'c', 0.0)
			_YShape(r, 'lr', Y_STICK)
		iX = iX + iW
	return iX

def _YOutChip(r, sLabel, sDir):
	# D-pad / LS / RS: a grey chip, white label and a white arrow glyph (text layer: above every shape); label + gap + arrow
	# centred as one unit, on whole pixels
	lay = g_tYLay
	L = g_oYL
	t = _WPx(L, r)
	iTw = _YPx(_YTW(Y_F_PAD[0], Y_F_PAD[1], sLabel) - string.atoi(Y_F_PAD[0][12:14]) / 100.0 * Y_F_PAD[1])		# ink width: no trailing spacing
	iG = _YPx(Y_CHIP_GAP)
	iA = _YPx(Y_TRI_BOX)
	if sDir == 'l' or sDir == 'r':
		iA = _YPx(Y_TRI_BOX * 0.7)
	iXs = t[0] + L.ox + int((t[2] - iTw - iG - iA) / 2.0)
	iYc = t[1] + L.oy + t[3] / 2.0
	_YText(lay[0], (((iXs - L.bx) / L.s), r[1], iTw / L.s, r[3]), sLabel, Y_F_PAD, Y_WHITE, 'l', 0.0)
	_YGlyph(lay[0], (iXs + iTw + iG + iA / 2.0 - L.bx) / L.s, (iYc - L.by) / L.s, sDir, Y_WHITE, Y_TRI_BOX)
	_YShape(r, 'lr', Y_STICK)

def _YRowPaint(d, bHot):
	# hover / bound state in place: recolour the four cells and the action text (only on a change)
	sAct = Y_ACTTXT
	if bHot:
		sAct = Y_WHITE
	for t in d['bg']:
		if bHot:
			_YPaint(t[0], t[2])
		else:
			_YPaint(t[0], t[1])
	p = G.Get(d['atext'], 'TGParagraph')
	if p is not None:
		p.SetColor(Col(sAct))
	d['hot'] = bHot
	pDyn = G.Get(g_iYDyn, 'TGPane')
	if pDyn is not None and bHot:
		pDyn.Layout()

# ---- the conflict tooltip ---------------------------------------------------------------
def _YTipShow(m):
	global g_iYTip
	_YTipHide()
	pRoot = YRoot()
	if pRoot is None:
		return
	L = g_oYL
	c, iTab, sOther, nOther = m['conf']
	sKey = string.upper(_YKeyName(c))
	sAct = _YCaption(sOther)
	if nOther > 1:
		sAct = sAct + ' AND %d MORE' % (nOther - 1)
	x = Y_ROWS_X + 4.0
	w = Y_TIP_W
	fPad = 10.67
	h = 6.67 + 13.0 + 2.67 + 17.0 + 2.67 + 14.0 + 8.0
	y = Y_ROWS_Y + m['vis'] * Y_PITCH + Y_ROW_H + 6.67
	if y + h > Y_LIST_BOT:
		y = Y_ROWS_Y + m['vis'] * Y_PITCH - 6.67 - h
	p = App.TGPane_Create(pRoot.GetWidth(), pRoot.GetHeight())
	_YFront(pRoot, p)
	g_iYTip = p.GetObjID()
	g_dYS['tip'] = m['i']
	xt = x + fPad
	yy = y + 6.67
	_YText(p, (xt, yy, w - 2.0 * fPad, 13.0), 'KEY CONFLICT', Y_F_TIP1, Y_WARN, 'l', 0.0)
	yy = yy + 13.0 + 2.67
	s1 = sKey + ' IS ALSO BOUND TO '
	s3 = ' (' + Y_TABLABELS[iTab] + ')'
	w1 = _YTW(Y_F_TIP2[0], Y_F_TIP2[1], s1)
	w2 = _YTW(Y_F_TIP2[0], Y_F_TIP2[1], sAct)
	_YText(p, (xt, yy, w1 + 2.0, 17.0), s1, Y_F_TIP2, Y_CHIPTXT, 'l', 0.0)
	_YText(p, (xt + w1, yy, w2 + 2.0, 17.0), sAct, Y_F_TIP2, Y_WARN, 'l', 0.0)
	_YText(p, (xt + w1 + w2, yy, w - 2.0 * fPad - w1 - w2, 17.0), s3, Y_F_TIP2, Y_CHIPTXT, 'l', 0.0)
	yy = yy + 17.0 + 2.67
	_YText(p, (xt, yy, w - 2.0 * fPad, 14.0), 'PRESSING ' + sKey + ' DOES BOTH. CLICK EITHER ROW TO REBIND IT.', Y_F_TIP3, Y_F2, 'l', 0.0)
	# 2 px orange border, black inside, a 4 px black margin round it (mock box-shadow)
	b = 1.33
	_YSolid(p, (x, y, w, b), Y_WARN)
	_YSolid(p, (x, y + h - b, w, b), Y_WARN)
	_YSolid(p, (x, y, b, h), Y_WARN)
	_YSolid(p, (x + w - b, y, b, h), Y_WARN)
	_YSolid(p, (x - 2.67, y - 2.67, w + 5.33, h + 5.33), Y_BLACK)
	p.Layout()

def _YTipHide():
	global g_iYTip
	p = G.Get(g_iYTip, 'TGPane')
	if p is not None:
		Kill(p)
	g_iYTip = None
	g_dYS['tip'] = -1

# ---- LOAD KEYS list / SAVE KEYS note (the BCLcars profile popup, _PPopLoad / _PPopNote, drawn in our root) ----------
def _YPopClose():
	global g_iYPop
	p = G.Get(g_iYPop, 'TGPane')
	if p is not None:
		Kill(p)
	g_iYPop = None
	g_dYS['pop'] = None

def _YPopShow():
	global g_iYPop, g_pYHits, g_tYLay, g_sYSurf
	p = G.Get(g_iYPop, 'TGPane')
	if p is not None:
		Kill(p)
	g_iYPop = None
	pRoot = YRoot()
	if pRoot is None or g_dYS.get('pop') is None:
		return
	pPop, pHits, lay = _YSurface(pRoot, pRoot.GetWidth(), pRoot.GetHeight())
	# _YSurface added it behind: move it to the front (behind the dim)
	pRoot.RemoveChild(pPop)
	_YFront(pRoot, pPop)
	g_iYPop = pPop.GetObjID()
	tH = g_pYHits
	tL = g_tYLay
	tS = g_sYSurf
	g_pYHits = pHits
	g_tYLay = lay
	g_sYSurf = 'p'
	try:
		# the click-off catcher first: every later hit goes in front of it
		_YHit((-g_oYL.bx / g_oYL.s, -g_oYL.by / g_oYL.s, g_oYL.W / g_oYL.s, g_oYL.H / g_oYL.s), _YAct('off', 0))
		if g_dYS['pop'] == 'load':
			_YPopLoad()
		else:
			_YPopNote()
	finally:
		g_pYHits = tH
		g_tYLay = tL
		g_sYSurf = tS
	pPop.Layout()

def _YPopBack(r):
	# BCLcars _PPopBack: dark panel, 2 px frame border with no top
	lay = g_tYLay
	x, y, w, h = r
	_YSolid(lay[2], (x, y, 2.0, h), CTOK['frame'])
	_YSolid(lay[2], (x + w - 2.0, y, 2.0, h), CTOK['frame'])
	_YSolid(lay[2], (x, y + h - 2.0, w, 2.0), CTOK['frame'])
	_YSolid(lay[2], (x, y, w, h), Y_POPBG)

def _YPopLoad():
	del g_lYPopNames[:]
	l = _YLayouts()
	lay = g_tYLay
	L = g_oYL
	x = Y_BTNS[0][0]
	y = Y_TAB_Y + Y_TAB_H + 4.0
	w = 300.0
	n = len(l)
	if n == 0:
		n = 1
	h = 8.0 + 20.0 + 4.0 + n * 30.0 + 10.0
	ix = x + 12.0
	iw = w - 24.0
	s = 'SAVED KEY LAYOUTS'
	tw = _YTW('Antonio600LS12', 13.0, s) + 24.0
	_YText(lay[0], (ix, y + 8.0, tw, 20.0), s, ('Antonio600LS12', 13.0), CTOK['ink'], 'l', 12.0)
	_YSolid(lay[2], (ix, y + 8.0, tw, 20.0), CTOK['frame2'])
	_YSolid(lay[2], (ix + tw + 4.0, y + 8.0, iw - tw - 4.0, 20.0), CTOK['filler'])
	yy = y + 8.0 + 20.0 + 4.0
	if not l:
		_YText(lay[0], (ix, yy, iw, 26.0), 'NONE YET. SAVE KEYS ADDS ONE.', ('Antonio500LS06', 13.0), CTOK['dim'], 'l', 4.0)
	i = 0
	for sName in l:
		g_lYPopNames.append(sName)
		rb = (ix, yy + 2.0, iw, 22.0)
		_YHit((ix, yy, iw, 26.0), _YAct('lay', i))
		_YText(lay[0], rb, string.upper(sName), Y_F_POP, Y_ACTTXT, 'l', 12.0)
		Slice3H(L, lay[2], rb, 'pop_entry')
		yy = yy + 30.0
		i = i + 1
	_YPopBack((x, y, w, h))

def _YPopNote():
	lay = g_tYLay
	w = 360.0
	x = Y_BTNS[1][0]
	y = Y_TAB_Y + Y_TAB_H + 4.0
	h = 8.0 + 24.0 + 8.0
	_YText(lay[0], (x + 14.0, y + 8.0, w - 28.0, 24.0), string.upper(g_dYS.get('note', '')), ('Antonio500LS04', 15.0), CTOK['text'], 'l', 0.0)
	_YPopBack((x, y, w, h))

# ---- layouts (options.cfg, the LCARS profile store) ---------------------------------------
def _YLayouts():
	l = []
	for s in string.split(_YCfgS('Configure LCARS', 'KeyLayoutList', ''), ';'):
		s = string.strip(s)
		if s and s not in l:
			l.append(s)
	return l

def _YSaveLayout():
	try:
		l = _YLayouts()
		i = 1
		while ('Layout %d' % i) in l:
			i = i + 1
		sName = 'Layout %d' % i
		sSec = 'Key Layout ' + sName
		pCfg = App.g_kConfigMapping
		n = 0
		iTab = 0
		while iTab < 4:
			for s in _YRowsOf(iTab):
				# k1: in slot order, '<key1>,<key2>,<pad keys...>' (0 = an empty KEY slot)
				t = _YSlotsNow(s)
				sV = string.join(map(str, [t[0], t[1]] + t[2]), ',')
				if sV == '0,0':
					sV = '0'
				pCfg.SetStringValue(sSec, s, sV)
				n = n + 1
			iTab = iTab + 1
		l.append(sName)
		pCfg.SetStringValue('Configure LCARS', 'KeyLayoutList', string.join(l, ';'))
		pCfg.SaveConfigFile('Options.cfg')
		Log('controls (H4c): key layout saved: %s (%d rows, [%s] in options.cfg)' % (sName, n, sSec))
		return 'Saved as ' + sName + '. It is in Load Keys from now on.'
	except:
		LogErr('controls save layout')
	return 'Could not save the layout. The error is in Logs\\BCUnifiedQoL.log.'

def _YApplyRow(sName, lCodes):
	# a row gets exactly lCodes: the stock ClearBinding calls, then the stock NewKeySelected BindKey calls per key
	if _YIsIts(sName):
		k = 0
		if lCodes:
			k = lCodes[0]
		_YTorp().SetPendingOf(sName, k)
		return
	t = _YSpec(sName)
	if t is None:
		return
	# B113: a row holding a key the stock defaults lock (Esc on Main Menu, the console key) is never cleared: the engine
	# refuses to bind a locked key again after ClearBinding (BCQoLController.LockedKeys), so Esc was lost. Only the
	# missing keys are added; a key cannot be taken off such a row (stock never lets that row change either).
	try:
		import BCQoLController
		lLive = _YKeys(sName)
		if BCQoLController._HasLocked(lLive):
			for c in lCodes:
				if c not in lLive:
					for b in t[1]:
						App.g_kKeyboardBinding.BindKey(c, b[0], b[1], b[2], b[3])
			_YOnce('locked' + sName, 'controls: %s holds a locked key %s, keys only added (asked %s)' % (sName, str(lLive), str(lCodes)))
			return
	except:
		LogErr('controls locked row ' + sName)
	for f in _YClearList(t[1]):
		App.g_kKeyboardBinding.ClearBinding(f[0], f[1], f[2])
	for c in lCodes:
		for b in t[1]:
			App.g_kKeyboardBinding.BindKey(c, b[0], b[1], b[2], b[3])

def _YLoadLayout(i):
	if i < 0 or i >= len(g_lYPopNames):
		return
	sName = g_lYPopNames[i]
	sSec = 'Key Layout ' + sName
	n = 0
	nErr = 0
	iTab = 0
	while iTab < 4:
		for s in _YRowsOf(iTab):
			if App.g_kConfigMapping.HasValue(sSec, s):
				l = []
				for x in string.split(_YCfgS(sSec, s, '0'), ','):
					try:
						c = string.atoi(string.strip(x))
					except:
						c = 0
					l.append(c)
				try:
					t = _YSlotsFromList(l)
					if _YIsIts(s):
						_YApplyRow(s, _YSlotKeys(t))
					else:
						_YApplySlots(s, t)
					n = n + 1
				except:
					nErr = nErr + 1
					LogErr('controls load row ' + s)
		iTab = iTab + 1
	Log('controls (H4c): key layout loaded: %s (%d rows set, %d failed)' % (sName, n, nErr))
	_YPersist()
	g_dYS['kdirty'] = 1

# ---- actions ---------------------------------------------------------------------------
def _YPersist():
	# what stock SaveKeyboardConfig (and the Options window's LostFocus) do: the engine writes scripts/KeyboardBinding.py; ITS keys to options.cfg
	try:
		# B113: a Main Menu row apply clears Esc too; stock locks Esc on that action, so it goes back before the save
		import BCQoLController
		BCQoLController.EnsureEsc('controls save')
	except:
		LogErr('controls Esc guard')
	try:
		App.g_kKeyboardBinding.GenerateMappingFile()
	except:
		LogErr('controls GenerateMappingFile')
	m = _YTorp()
	if m is not None:
		try:
			m.SaveActionKeys()
		except:
			LogErr('controls ITS save')
	try:
		App.g_kConfigMapping.SaveConfigFile('Options.cfg')		# k1: the [ControlsNX] slot order
	except:
		LogErr('controls slot order save')
	Log('controls (H4c): key bindings written')

def _YDefault():
	# stock DefaultKeyboardConfig (BCQoLTorpedo's replacement when it is in: _KC_DefaultKey after the rebuild), minus the screen rebuild
	App.g_kKeyboardBinding.RebuildMappingFromFile('DefaultKeyboardBinding')
	m = _YTorp()
	if m is not None:
		try:
			m._KC_DefaultKey()
		except:
			LogErr('controls ITS default')
	m = sys.modules.get('BCQoLController')
	if m is not None and hasattr(m, 'ResetDefaults'):
		# B220: the pad's default binds on top, copied from the default keys just rebuilt (pad thread: DEFAULT = stock reset
		# then the pad defaults). Not BindDefaults: it reads the save the game loaded at boot and put old keys back.
		try:
			m.ResetDefaults()
		except:
			LogErr('controls pad defaults')
	# k1: the saved slot order goes with the old keys (the defaults show oldest first: the stock key in KEY 1)
	_YSlotReset()
	Log('controls (H4c): default key bindings loaded')
	_YPersist()
	g_dYS['kdirty'] = 1

def _YSlotReset():
	try:
		iTab = 0
		while iTab < 4:
			for s in _YRowsOf(iTab):
				if App.g_kConfigMapping.HasValue(Y_SLOT_SEC, s):
					App.g_kConfigMapping.SetStringValue(Y_SLOT_SEC, s, '')
			iTab = iTab + 1
	except:
		LogErr('controls slot reset')

def _YSetTab(i):
	if i == g_dYS['tab']:
		return
	g_dYS['tab'] = i
	# the hidden stock list follows (ShowXxxControls sets g_pcKeyboardConfigPane, so the tab is remembered as stock does)
	try:
		pWin = _YStockWin()
		pKC = _YKC()
		if pWin is not None and pKC is not None:
			getattr(pKC, Y_SHOWFUNCS[i])(pWin, None)
			pWin.SetNotVisible()
	except:
		LogErr('controls stock tab')

def _YScroll(n):
	iT = g_dYS['tab']
	g_dYS['off'][iT] = g_dYS['off'].get(iT, 0) + n
	if g_dYS['off'][iT] < 0:
		g_dYS['off'][iT] = 0
	_YDyn()

def _YModal():
	try:
		pTop = App.TopWindow_GetTopWindow()
		p = App.ModalDialogWindow_Cast(pTop.FindMainWindow(App.MWT_MODAL_DIALOG))
		if Ok(p):
			return p
	except:
		pass
	return None

def _YModalUp():
	p = _YModal()
	if p is None:
		return 0
	try:
		return p.IsVisible() != 0
	except:
		return 0

def _YClearBind(sWhy):
	if g_dYS.get('bindname') is not None:
		g_dYS['bindrow'] = -1
		g_dYS['bindname'] = None
		g_dYS['bindslot'] = -1

def _YBind(iRow, iSlot = -1):
	# the stock rebind: the event the stock row button sends (CreateKeyboardConfigButton), handed to ChangeKeyCommand on the stock list
	# window (the brief's direct call); posted to the window instead if the call fails before the modal is up.  iSlot = the cell
	# clicked (0 KEY 1, 1 KEY 2, 2 PAD, -1 the action cell): where the new key goes (k1 slots)
	lRows = g_dYS.get('rows', [])
	if iRow < 0 or iRow >= len(lRows):
		return
	sName = lRows[iRow]
	pWin = _YStockWin()
	pKC = _YKC()
	if pWin is None or pKC is None:
		Log('controls (H4c): rebind %s: no stock list window' % sName)
		return
	g_dYS['bindrow'] = iRow
	g_dYS['bindname'] = sName
	g_dYS['bindslot'] = iSlot
	g_dYS['nlog'] = 0
	pEvent = App.TGStringEvent_Create()
	pEvent.SetString(sName)
	pEvent.SetDestination(pWin)
	pEvent.SetEventType(App.ET_OKAY)
	try:
		pKC.ChangeKeyCommand(pWin, pEvent)
		Log('controls (H4c): rebind %s: stock key modal (direct call)' % sName)
	except:
		LogErr('controls ChangeKeyCommand')
		if not _YModalUp():
			App.g_kEventManager.AddEvent(pEvent)
			Log('controls (H4c): rebind %s: event posted to the stock list window instead' % sName)
			return
	if not _YModalUp():
		# ChangeKeyCommand returned without a modal (stock: the Options window not active / not completely visible)
		Log('controls (H4c): rebind %s: no modal is up after the call' % sName)
		_YClearBind('no modal')
		return
	for d in g_lYRows:
		if d['i'] == iRow and not d['hot']:
			_YRowPaint(d, 1)

def _YDo(i):
	global g_iYRedraw
	if i == -1:
		_YScroll(-3)
		return
	if i == -2:
		_YScroll(3)
		return
	if i < 0 or i >= len(g_lYAct):
		return
	sName, arg = g_lYAct[i]
	if sName == 'off':
		_YPopClose()
		_YRedraw()
		return
	if sName == 'lay':
		_YLoadLayout(arg)
		_YPopClose()
		_YRedraw()
		return
	if g_dYS.get('pop') is not None:
		_YPopClose()
		_YRedraw()
	if sName == 'tab':
		_YSetTab(arg)
		_YRedraw()
	elif sName == 'up':
		_YScroll(-1)
	elif sName == 'dn':
		_YScroll(1)
	elif sName == 'cell':
		_YBind(arg[0], arg[1])
	elif sName == 'row' or sName == 'mark':
		_YBind(arg)
	elif sName == 'default':
		try:
			_YDefault()
		except:
			LogErr('controls default')
		_YRedraw()
	elif sName == 'save':
		g_dYS['note'] = _YSaveLayout()
		g_dYS['pop'] = 'save'
		_YRedraw()
	elif sName == 'load':
		g_dYS['pop'] = 'load'
		_YRedraw()

# ---- events --------------------------------------------------------------------------
def _YOnClick(pObject, pEvent):
	try:
		g_lYPend.append(App.TGIntEvent_Cast(pEvent).GetInt())
	except:
		LogErr('controls click')
	pObject.CallNextHandler(pEvent)

def _YOnWheel(pObject, pEvent):
	try:
		if _YLive() and g_dYS.get('pop') is None and not g_dYS.get('modal', 0):
			# no TGKeyboardEvent_Cast in this build (live log 11-20 07:2x, AttributeError): the event itself carries
			# GetKeyState / GetUnicode, as lcars_newgame _NOnWheel uses it
			pK = pEvent
			if pK.GetKeyState() == App.TGKeyboardEvent.KS_KEYDOWN:
				iU = pK.GetUnicode()
				if iU == getattr(App, 'WC_SCROLL_WHEEL_UP', None):
					g_lYPend.append(-1)
				elif iU == getattr(App, 'WC_SCROLL_WHEEL_DOWN', None):
					g_lYPend.append(-2)
	except:
		LogErr('controls wheel event')
	pObject.CallNextHandler(pEvent)

# ---- the poll ----------------------------------------------------------------------------
def _YState(d, p):
	if not p.IsVisible():
		return 'hid'
	if d['dis'] or not p.IsEnabled():
		return 'dis'
	iID = d['btn']
	if PressHeld(iID):
		PressCheck(p)
		if PressHeld(iID):
			if d['sel']:
				return 'prsel'
			return 'prs'
	if d['sel']:
		return 'sel'
	if p.IsHighlighted():
		return 'hov'
	return 'n'

class _YSvcC:
	def __init__(self):
		self.pProcess = None
		self.nTick = 0

	def Start(self):
		if self.pProcess is not None:
			return
		try:
			self.pProcess = App.PythonMethodProcess()
			self.pProcess.SetInstance(self)
			self.pProcess.SetFunction('Fire')
			self.pProcess.SetPriority(App.TimeSliceProcess.CRITICAL)
			self.pProcess.SetDelay(0.033)
			self.pProcess.SetDelayUsesGameTime(0)
		except:
			self.pProcess = None
			LogErr('controls poll')

	def Fire(self, dTimeAvailable):
		try:
			self._Poll()
		except:
			LogErr('controls poll')

	def _Poll(self):
		global g_iYRedraw, g_iYDynDirty, g_fYDynT, g_iYLayout
		pRoot = YRoot()
		if pRoot is None:
			# the page is gone with the stock keyboard pane (another category, the screen closed)
			self.pProcess = None
			return
		self.nTick = self.nTick + 1
		fNow = _WNow()
		_YFrameRight()
		# a modal up: our bind modal (keep the row lit) or another one (the quit dialog: dim the page like the rest)
		bUp = _YModalUp()
		if bUp != g_dYS.get('modal', 0):
			g_dYS['modal'] = bUp
			iAct = -1
			try:
				iAct = App.TopWindow_GetTopWindow().FindMainWindow(App.MWT_OPTIONS).IsWindowActive()
			except:
				pass
			Log('controls (H4c): modal dialog %s (bind row %s, options window active %s)' % (['down', 'up'][bUp], str(g_dYS.get('bindname')), str(iAct)))
			if not bUp:
				_YClearBind('modal down')
		bDim = bUp and g_dYS.get('bindname') is None
		if bDim != g_dYS.get('dim', 0):
			pDim = G.Get(g_iYDim, 'TGPane')
			if pDim is not None:
				if bDim:
					pDim.SetVisible()
					pDim.Layout()
				else:
					pDim.SetNotVisible()
			g_dYS['dim'] = bDim
		if g_dYS.get('persist', 0) and not bUp:
			g_dYS['persist'] = 0
			_YPersist()
		while g_lYPend:
			i = g_lYPend[0]
			del g_lYPend[0]
			try:
				_YDo(i)
			except:
				LogErr('controls click %d' % i)
			if YRoot() is None:
				self.pProcess = None
				return
		if g_iYRedraw:
			g_iYRedraw = 0
			g_iYDynDirty = 0
			try:
				_YBuild()
			except:
				LogErr('controls build')
				_YGiveUp('build error')
				self.pProcess = None
			return
		if g_iYDynDirty and fNow - g_fYDynT >= 0.1:
			g_iYDynDirty = 0
			g_fYDynT = fNow
			try:
				_YBuildDyn()
			except:
				LogErr('controls rows build')
			return
		if g_iYLayout > 0:
			g_iYLayout = g_iYLayout - 1
			for iID in (g_iYStatic, g_iYDyn):
				p = G.Get(iID, 'TGPane')
				if p is not None:
					p.Layout()
		# controls: hover / press / selected (BCQoLLcarsMP _XSvcC)
		for d in g_lYCtl:
			p = G.Get(d['btn'], 'STButton')
			if p is not None:
				sState = _YState(d, p)
				if sState != d['state']:
					self._Change(d, sState, fNow)
				self._Step(d, _TTarget(d, sState, fNow)[0], fNow)
		# rows: hovered or being bound = lit
		for d in g_lYRows:
			b = d['i'] == g_dYS.get('bindrow', -1)
			if not b and not bUp:
				for iID in d['btns']:
					p = G.Get(iID, 'STButton')
					if p is not None and p.IsHighlighted():
						b = 1
			if b != d['hot']:
				_YRowPaint(d, b)
		# conflict marks: the tooltip while one is hovered
		iTip = -1
		mTip = None
		if not bUp and g_dYS.get('pop') is None:
			for m in g_lYMarks:
				p = G.Get(m['btn'], 'STButton')
				if p is not None and p.IsHighlighted():
					iTip = m['i']
					mTip = m
		if iTip != g_dYS.get('tip', -1):
			if mTip is not None:
				_YTipShow(mTip)
			else:
				_YTipHide()

	def _Change(self, d, sState, fNow):
		sC, sInk = _TTarget(d, sState, fNow)
		for i in d['texts']:
			pT = G.Get(i, 'TGParagraph')
			if pT is not None:
				pT.SetColor(Col(sInk))
		if (sState == 'hov' or d['state'] == 'hov') and d['state'] is not None \
				and sState[:3] != 'prs' and d['state'][:3] != 'prs':
			tTo = _WRGB(sC)
			fDur = Y_FADE_OUT
			if tTo[0] + tTo[1] + tTo[2] > d['cur'][0] + d['cur'][1] + d['cur'][2]:
				fDur = Y_FADE_IN
			d['fade'] = (d['cur'], fNow, fDur)
		else:
			d['fade'] = None
		d['state'] = sState

	def _Step(self, d, sC, fNow):
		tTo = _WRGB(sC)
		e = d['fade']
		if e is not None:
			f = (fNow - e[1]) / e[2]
			if f >= 1.0:
				d['fade'] = None
			else:
				if f < 0.0:
					f = 0.0
				f = f * f * (3.0 - 2.0 * f)
				a = e[0]
				tTo = (a[0] + (tTo[0] - a[0]) * f, a[1] + (tTo[1] - a[1]) * f, a[2] + (tTo[2] - a[2]) * f)
		if tTo != d['cur']:
			d['cur'] = tTo
			for t in d['shapes']:
				_NPaint({'shape': t}, tTo)

YSvc = _YSvcC()

g_lYOwn = list(globals().keys())
