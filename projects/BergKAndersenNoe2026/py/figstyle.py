"""Figure style for the paper (November 2026).

Every figure in the paper is drawn at the size it is printed (full or half text width), so text in
all figures has the same size, and is typeset with LaTeX in the document's font (Latin Modern).

Colours carry one meaning throughout the paper:
    virgin material   blue      VIRGIN
    recycled material green     RECYCLED
    total / aggregate charcoal  TOTAL
Model specifications or parameter values compared in one plot get no colour of their own: they are drawn
in charcoal and told apart by line style, the baseline solid with filled markers and the alternative
dashed with open markers (VARIANT_LINES, VARIANT_MARKERS), so they also read in black and white.
Blue and green pass the colour-vision checks of the dataviz skill's validate_palette.js on a white
surface (CVD Delta E 20.6, normal-vision 21.6, contrast >= 3:1); charcoal is a neutral.
"""
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

TEXTWIDTH = 6.27            # inches: A4 with 1 inch margins
FULL = TEXTWIDTH            # \includegraphics[width=\textwidth]
HALF = 0.49 * TEXTWIDTH     # \includegraphics[width=\textwidth] inside a .49\textwidth subfigure

VIRGIN, RECYCLED, TOTAL = '#2a78d6', '#199e70', '#52514e'
INK, MUTED, GRID, AXIS = '#0b0b0b', '#898781', '#e1e0d9', '#898781'
SOURCE_COLORS = {'Virgin': VIRGIN, 'Recycled': RECYCLED, 'Total': TOTAL}
VARIANT_LINES = ({'color': TOTAL, 'linestyle': '-'}, {'color': TOTAL, 'linestyle': (0, (4, 2))})
VARIANT_MARKERS = ({'marker': 'o', 'markerfacecolor': TOTAL},
                   {'marker': 'o', 'markerfacecolor': 'white', 'markeredgewidth': 0.9})
MATERIALS = ['Metal', 'Paper', 'Plastic', 'Rubber', 'Textile']
AGGREGATE = 'All materials'


def setup(usetex=True):
	""" Apply the paper's style. usetex=False falls back to Latin Modern via mathtext (no LaTeX needed). """
	mpl.rcdefaults()
	rc = {
		'figure.dpi': 150, 'savefig.dpi': 300, 'pdf.fonttype': 42, 'figure.constrained_layout.use': True,
		'font.family': 'serif', 'font.size': 9, 'axes.labelsize': 9, 'xtick.labelsize': 8.5,
		'ytick.labelsize': 8.5, 'legend.fontsize': 8.5,
		'text.usetex': usetex,
		'text.latex.preamble': r'\usepackage[T1]{fontenc}\usepackage{lmodern}\usepackage{amsmath}',
		'axes.edgecolor': AXIS, 'axes.linewidth': 0.6, 'axes.labelcolor': INK, 'axes.axisbelow': True,
		'axes.spines.top': False, 'axes.spines.right': False, 'axes.grid': False,
		'grid.color': GRID, 'grid.linewidth': 0.5, 'grid.linestyle': '-',
		'xtick.color': AXIS, 'ytick.color': AXIS, 'xtick.labelcolor': INK, 'ytick.labelcolor': INK,
		'xtick.major.size': 2.5, 'ytick.major.size': 2.5, 'xtick.major.width': 0.6, 'ytick.major.width': 0.6,
		'xtick.direction': 'out', 'ytick.direction': 'out',
		'lines.linewidth': 1.4, 'lines.markersize': 3.5, 'lines.solid_capstyle': 'round',
		'legend.frameon': False, 'legend.handlelength': 1.4, 'legend.handleheight': 0.7,
		'legend.handletextpad': 0.5, 'legend.columnspacing': 1.2, 'legend.borderaxespad': 0.0,
	}
	if not usetex:
		rc.update({'font.serif': ['Latin Modern Roman', 'CMU Serif', 'DejaVu Serif'], 'mathtext.fontset': 'cm'})
	mpl.rcParams.update(rc)


def legend_top(ax, ncol=None, **kwargs):
	""" One-row legend above the plot area, left-aligned with it, no frame. """
	handles, labels = ax.get_legend_handles_labels()
	return ax.legend(handles, labels, loc='lower left', bbox_to_anchor=(0, 1.02), ncol=ncol or len(labels), **kwargs)


def reference(ax, y=None, x=None):
	""" A solid reference line at a value the reader compares with (zero change, a rate of one). """
	if y is not None:
		ax.axhline(y, color=TOTAL, linewidth=0.6, zorder=1)
	if x is not None:
		ax.axvline(x, color=TOTAL, linewidth=0.6, zorder=1)


def calibrated(ax, x, label='Calibrated'):
	""" Mark the calibrated value of a swept parameter: a dashed hairline with a small label at the top. """
	ax.axvline(x, color=MUTED, linewidth=0.7, linestyle=(0, (2, 2)), zorder=1)
	ax.annotate(label, xy=(x, 1), xycoords=('data', 'axes fraction'), xytext=(3, -2), textcoords='offset points',
				ha='left', va='top', fontsize=8, color=MUTED)


def hbar_materials(ax, df, xlabel=r'Change in 2030 (\%)', series=('Virgin', 'Recycled', 'Total')):
	""" Horizontal grouped bars: one group per material (rows of df), one bar per source (columns of df).
		The aggregate row, if present, is set apart from the material groups below a hairline. """
	cats = list(df.index)
	ypos, y = {}, 0.0
	for c in cats:
		if c == AGGREGATE:
			y += 0.4
		ypos[c] = y
		y += 1
	h, gap = 0.25, 0.04
	for j, s in enumerate(series):
		off = (j - (len(series) - 1) / 2) * (h + gap)
		ax.barh([ypos[c] + off for c in cats], df[s].values, height=h, color=SOURCE_COLORS[s], label=s, linewidth=0, zorder=2)
	ax.set_yticks([ypos[c] for c in cats], cats)
	ax.set_ylim(y - 0.45, -0.55)
	if AGGREGATE in cats and len(cats) > 1:
		ax.axhline(ypos[AGGREGATE] - 0.7, color=GRID, linewidth=0.6, zorder=1)
	reference(ax, x=0)
	ax.xaxis.grid(True)
	ax.tick_params(axis='y', length=0)
	ax.spines['left'].set_visible(False)
	ax.xaxis.set_major_locator(MaxNLocator(nbins=5))
	ax.margins(x=0.06)
	ax.set_xlabel(xlabel)
	return ax


def save(fig, path):
	fig.savefig(path)
	plt.close(fig)
