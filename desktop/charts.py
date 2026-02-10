from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

# Updated color theme - Cyan/Teal/Emerald palette
THEME_BG = "#0d1218"
GRID = "#1e303c"
TEXT = "#e0f2fe"
TEXT_MUTED = "#94a3b8"

# New color palette
COL_CYAN = "#06b6d4"
COL_TEAL = "#14b8a6"
COL_EMERALD = "#10b981"
COL_PURPLE = "#a78bfa"
COL_ORANGE = "#fb923c"
COL_PINK = "#ec4899"

class MplCanvas(FigureCanvas):
    def __init__(self):
        self.fig = Figure(figsize=(8, 5), dpi=100, facecolor=THEME_BG)
        self.ax = self.fig.add_subplot(111)
        super().__init__(self.fig)

        self.fig.patch.set_facecolor(THEME_BG)
        self.ax.set_facecolor(THEME_BG)
        self.ax.tick_params(colors=TEXT_MUTED, labelsize=10)
        for spine in self.ax.spines.values():
            spine.set_color(GRID)
            spine.set_linewidth(1)

    def _style(self, title: str):
        if title:
            self.ax.set_title(title, color="#22d3ee", fontsize=15, fontweight="bold", pad=20)
        self.ax.grid(True, color=GRID, alpha=0.08, linewidth=0.8)
        self.ax.tick_params(colors=TEXT_MUTED, labelsize=11)
        for spine in self.ax.spines.values():
            spine.set_color(GRID)

    def clear(self, title=""):
        self.ax.clear()
        self.ax.set_facecolor(THEME_BG)
        self._style(title)
        self.draw()

    def doughnut(self, labels, values, title=""):
        """Create a doughnut chart with cyan/teal/emerald color palette"""
        self.ax.clear()
        self.ax.set_facecolor(THEME_BG)
        
        if not labels or not values:
            self._style(title)
            self.draw()
            return
        
        # Color mapping for equipment types
        color_map = {
            'Pump': COL_CYAN,
            'Condenser': COL_EMERALD,
            'Compressor': COL_PURPLE,
            'Valve': COL_ORANGE,
            'HeatExchanger': COL_PINK
        }
        
        # Generate colors based on labels
        colors = []
        for i, label in enumerate(labels):
            if label in color_map:
                colors.append(color_map[label])
            else:
                # Fallback colors for unknown types
                palette = [COL_CYAN, COL_EMERALD, COL_PURPLE, COL_ORANGE, COL_PINK, COL_TEAL]
                colors.append(palette[i % len(palette)])
        
        # Create doughnut chart
        wedges, texts, autotexts = self.ax.pie(
            values, 
            labels=labels,
            colors=colors,
            autopct='%1.1f%%',
            startangle=90,
            wedgeprops=dict(width=0.35, edgecolor=THEME_BG, linewidth=2),
            textprops={'color': TEXT, 'fontsize': 11, 'fontweight': '600'}
        )
        
        # Style percentage text
        for autotext in autotexts:
            autotext.set_color('#ffffff')
            autotext.set_fontsize(12)
            autotext.set_fontweight('700')
        
        self.ax.set_facecolor(THEME_BG)
        
        if title:
            self.ax.set_title(title, color="#22d3ee", fontsize=15, fontweight="bold", pad=20)
        
        self.fig.tight_layout()
        self.draw()

    def bar(self, labels, values, title=""):
        """Deprecated - redirects to doughnut chart for better visualization"""
        self.doughnut(labels, values, title)

    def lines(self, xlabels, series_dict, title=""):
        """Create multi-line chart with gradient fill and enhanced styling"""
        self.ax.clear()
        self.ax.set_facecolor(THEME_BG)

        # Color scheme for different lines
        colors = {
            "Flow": COL_CYAN,
            "Pressure": COL_EMERALD,
            "Temp": COL_PURPLE,
        }

        for name, y in series_dict.items():
            if not y:
                continue
            
            color = colors.get(name, COL_CYAN)
            
            # Plot line with markers
            self.ax.plot(
                xlabels,
                y,
                label=name,
                color=color,
                linewidth=3,
                marker="o",
                markersize=8,
                markerfacecolor=color,
                markeredgecolor="#ffffff",
                markeredgewidth=2
            )
            
            # Add gradient fill under the line
            self.ax.fill_between(
                range(len(xlabels)), 
                y, 
                alpha=0.15, 
                color=color
            )

        self._style(title)
        
        # Enhanced legend
        if series_dict:
            legend = self.ax.legend(
                loc='upper left',
                framealpha=0.9,
                facecolor='#14212d',
                edgecolor=GRID,
                fontsize=11,
                labelcolor=TEXT
            )
            legend.get_frame().set_linewidth(1.5)
        
        self.fig.tight_layout()
        self.draw()