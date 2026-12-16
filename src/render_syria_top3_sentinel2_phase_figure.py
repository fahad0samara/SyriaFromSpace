from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'outputs/reports/syria_top3_sentinel2_phase_comparison.csv'
OUTPUT = ROOT / 'outputs/figures/syria_top3_sentinel2_seasonal_comparison.png'
PHASES = ['Autumn', 'Winter', 'Spring']
ARABIC_PHASES = {'Autumn': 'الخريف', 'Winter': 'الشتاء', 'Spring': 'الربيع'}
GOVERNORATES = [
    ('Al-Hasakeh', 'Al-Hasakeh · C017 (423 cells)'),
    ('Aleppo', 'Aleppo · C002 (268 cells)'),
    ('Hama', 'Hama · C003 (73 cells)'),
]
COLORS = ['#2b6f8a', '#a46c24', '#4c8b57']


def main():
    if not SOURCE.exists():
        raise FileNotFoundError(SOURCE)
    df = pd.read_csv(SOURCE)
    required = {'cluster_id', 'governorate', 'phase', 'ndvi_delta_median',
                'ndvi_delta_q25', 'ndvi_delta_q75',
                'fraction_delta_below_minus_0_02_pct'}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f'Missing source columns: {sorted(missing)}')
    if len(df) != 9 or set(df['phase']) != set(PHASES):
        raise ValueError(f'Expected 9 governorate-phase rows; got {len(df)}')
    if df.duplicated(['governorate', 'phase']).any():
        raise ValueError('Duplicate governorate-phase rows in source table')

    # Shape Arabic labels for Matplotlib and use a font with full Arabic coverage.
    try:
        import arabic_reshaper
        from bidi.algorithm import get_display
        arabic_font = Path(r'C:\Windows\Fonts\tahoma.ttf')
        if not arabic_font.exists():
            candidates = [Path(r'C:\Windows\Fonts\arial.ttf'), Path(r'C:\Windows\Fonts\simpo.ttf')]
            arabic_font = next((p for p in candidates if p.exists()), None)
        if arabic_font is None:
            raise ImportError('No Arabic-capable Windows font found')
        fp = font_manager.FontProperties(fname=str(arabic_font))
        phase_labels = [get_display(arabic_reshaper.reshape(ARABIC_PHASES[p])) for p in PHASES]
    except ImportError:
        # Keep the renderer portable; English labels are preferable to broken Arabic glyphs.
        fp = font_manager.FontProperties(family='DejaVu Sans')
        phase_labels = PHASES

    plt.rcParams.update({
        'font.family': 'DejaVu Sans', 'font.size': 10,
        'axes.titleweight': 'bold', 'axes.edgecolor': '#cbd5d1',
        'axes.labelcolor': '#34433d', 'xtick.color': '#34433d',
        'ytick.color': '#34433d', 'figure.facecolor': '#fbfcfa',
        'axes.facecolor': '#fbfcfa', 'savefig.facecolor': '#fbfcfa',
    })
    fig, axs = plt.subplots(2, 3, figsize=(15, 8.5), sharex='col',
                            gridspec_kw={'height_ratios': [1.15, .85]})
    fig.subplots_adjust(top=.84, bottom=.15, left=.07, right=.98,
                        hspace=.32, wspace=.22)
    for j, (gov, title) in enumerate(GOVERNORATES):
        g = df[df.governorate == gov].set_index('phase').loc[PHASES]
        x = range(3)
        med = g.ndvi_delta_median.to_numpy()
        lo = g.ndvi_delta_q25.to_numpy()
        hi = g.ndvi_delta_q75.to_numpy()
        ax = axs[0, j]
        ax.axhline(0, color='#68766f', lw=1, ls='--', zorder=0)
        ax.fill_between(list(x), lo, hi, color=COLORS[j], alpha=.16, lw=0)
        ax.plot(list(x), med, marker='o', ms=7, lw=2.6, color=COLORS[j], zorder=3)
        for xx, value in zip(x, med):
            ax.annotate(f'{value:+.3f}', (xx, value),
                        xytext=(0, 10 if value >= 0 else -18),
                        textcoords='offset points', ha='center', fontsize=9,
                        fontweight='bold', color='#26352f')
        ax.set_title(title, fontsize=12, pad=12)
        ax.set_xticks(list(x), phase_labels,
                      fontproperties=fp, fontsize=12)
        ax.set_ylabel('NDVI difference' if j == 0 else '')
        ax.grid(axis='y', alpha=.18)
        ax.spines[['top', 'right']].set_visible(False)

        ax2 = axs[1, j]
        values = g.fraction_delta_below_minus_0_02_pct.to_numpy()
        bars = ax2.bar(list(x), values, width=.56, color=COLORS[j], alpha=.88)
        ax2.set_ylim(0, 105)
        ax2.set_xticks(list(x), phase_labels,
                       fontproperties=fp, fontsize=12)
        ax2.set_ylabel('% pixels with ΔNDVI < −0.02' if j == 0 else '')
        ax2.grid(axis='y', alpha=.18)
        ax2.set_axisbelow(True)
        ax2.spines[['top', 'right']].set_visible(False)
        for bar, value in zip(bars, values):
            ax2.text(bar.get_x() + bar.get_width()/2, value + 2,
                     f'{value:.1f}%', ha='center', va='bottom',
                     fontsize=9, fontweight='bold', color='#26352f')

    fig.suptitle('Seasonal Sentinel-2 NDVI comparison across three selected hotspot polygons',
                 fontsize=16, fontweight='bold', color='#20332b', y=.975)
    fig.text(.5, .925, '2024–25 minus 2023–24  |  Sentinel-2 L2A  |  matched 30 m pixels',
             ha='center', fontsize=11, color='#52625a')
    fig.text(.5, .075, 'Three selected hotspots only  •  Autumn, winter and spring  •  Shaded range: Q25–Q75',
             ha='center', fontsize=9, color='#52625a')
    fig.text(.5, .045, 'NDVI change is not crop yield or confirmed damage; a two-season comparison does not establish causality.',
             ha='center', fontsize=9, color='#52625a')
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUTPUT, dpi=190, bbox_inches='tight')
    plt.close(fig)
    print('FIGURE_READY', OUTPUT, OUTPUT.stat().st_size)


if __name__ == '__main__':
    main()
