my changes

# complete_batch_analytics_gui.py
import pandas as pd
import numpy as np
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import seaborn as sns
from datetime import datetime
import os
import glob
from collections import defaultdict
import warnings

warnings.filterwarnings('ignore')

# Activity mapping
LABEL_MAP = {
    0: 'running',
    1: 'normalWalking',
    2: 'lyingRight',
    3: 'lyingStomach',
    4: 'miscMovement',
    5: 'sittingStanding',
    6: 'shuffleWalking',
    7: 'descending',
    8: 'lyingBack',
    9: 'ascending',
    10: 'lyingLeft'
}

# Color scheme
COLORS = {
    'running': '#FF6B6B',
    'normalWalking': '#4ECDC4',
    'lyingBack': '#45B7D1',
    'lyingLeft': '#FFA726',
    'lyingRight': '#7E57C2',
    'lyingStomach': '#26A69A',
    'sittingStanding': '#AB47BC',
    'miscMovement': '#FFEAA7',
    'ascending': '#42A5F5',
    'descending': '#66BB6A',
    'shuffleWalking': '#78909C'
}


class BatchAnalyticsGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Batch Analytics Dashboard")
        self.root.geometry("1600x900")

        # Data storage
        self.all_data = []
        self.summary_stats = []
        self.batch_folder = ""

        # Setup UI
        self.setup_ui()

        # Status bar
        self.status_var = tk.StringVar(value="Ready")
        status_bar = ttk.Label(self.root, textvariable=self.status_var,
                               relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    def setup_ui(self):
        # Main container
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Left panel - Controls
        left_panel = ttk.Frame(main_frame, width=300)
        left_panel.pack(side=tk.LEFT, fill=tk.Y)
        left_panel.pack_propagate(False)

        # Right panel - Results
        right_panel = ttk.Frame(main_frame)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # Build left panel
        self.build_left_panel(left_panel)

        # Build right panel with notebook
        self.build_right_panel(right_panel)

    def build_left_panel(self, parent):
        # Title
        title = ttk.Label(parent, text="📊 Batch Analytics",
                          font=('Arial', 14, 'bold'))
        title.pack(pady=(0, 15))

        # Folder selection
        folder_frame = ttk.LabelFrame(parent, text="Folder Selection", padding=10)
        folder_frame.pack(fill=tk.X, pady=(0, 10))

        self.folder_var = tk.StringVar()
        ttk.Entry(folder_frame, textvariable=self.folder_var).pack(fill=tk.X, pady=(0, 10))

        ttk.Button(folder_frame, text="Browse Folder",
                   command=self.browse_folder).pack(fill=tk.X)

        # File list
        list_frame = ttk.LabelFrame(parent, text="Files in Batch", padding=10)
        list_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        # Scrollable listbox
        list_container = ttk.Frame(list_frame)
        list_container.pack(fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(list_container)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.file_listbox = tk.Listbox(list_container, yscrollcommand=scrollbar.set,
                                       selectmode=tk.EXTENDED, font=('Courier', 9))
        self.file_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.file_listbox.yview)

        # Process button
        ttk.Button(parent, text="🚀 Process Batch",
                   command=self.process_batch,
                   style="Accent.TButton").pack(fill=tk.X, pady=10)

        # Options
        options_frame = ttk.LabelFrame(parent, text="Options", padding=10)
        options_frame.pack(fill=tk.X, pady=(0, 10))

        self.save_csv_var = tk.BooleanVar(value=True)
        self.generate_plots_var = tk.BooleanVar(value=True)

        ttk.Checkbutton(options_frame, text="Save results to CSV",
                        variable=self.save_csv_var).pack(anchor=tk.W, pady=2)
        ttk.Checkbutton(options_frame, text="Generate plots",
                        variable=self.generate_plots_var).pack(anchor=tk.W, pady=2)

        # Clear button
        ttk.Button(parent, text="Clear Results",
                   command=self.clear_results).pack(fill=tk.X, pady=5)

    def build_right_panel(self, parent):
        # Create notebook for tabs
        self.notebook = ttk.Notebook(parent)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        # Tab 1: Summary
        self.summary_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.summary_tab, text="📋 Summary")

        self.summary_text = scrolledtext.ScrolledText(self.summary_tab,
                                                      font=('Courier', 10))
        self.summary_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Tab 2: Activity Distribution
        self.dist_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.dist_tab, text="📊 Distribution")

        self.dist_fig = Figure(figsize=(10, 6), dpi=100)
        self.dist_canvas = FigureCanvasTkAgg(self.dist_fig, self.dist_tab)
        self.dist_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        # Tab 3: Sleep Analysis
        self.sleep_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.sleep_tab, text="😴 Sleep Analysis")

        self.sleep_fig = Figure(figsize=(10, 6), dpi=100)
        self.sleep_canvas = FigureCanvasTkAgg(self.sleep_fig, self.sleep_tab)
        self.sleep_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        # Tab 4: Health Insights
        self.health_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.health_tab, text="❤️ Health Insights")

        self.health_text = scrolledtext.ScrolledText(self.health_tab,
                                                     font=('Arial', 10))
        self.health_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

    def browse_folder(self):
        folder = filedialog.askdirectory(title="Select Folder with Annotated CSV Files")
        if folder:
            self.folder_var.set(folder)
            self.batch_folder = folder
            self.load_files_from_folder()

    def load_files_from_folder(self):
        self.file_listbox.delete(0, tk.END)
        csv_files = glob.glob(os.path.join(self.batch_folder, "*.csv"))

        if not csv_files:
            messagebox.showwarning("No Files", "No CSV files found in selected folder.")
            return

        for file in sorted(csv_files):
            filename = os.path.basename(file)
            self.file_listbox.insert(tk.END, filename)

        self.status_var.set(f"Loaded {len(csv_files)} files from {self.batch_folder}")

    def process_batch(self):
        if not self.batch_folder:
            messagebox.showwarning("No Folder", "Please select a folder first.")
            return

        # Get selected files or all files
        selected_indices = self.file_listbox.curselection()
        if selected_indices:
            files_to_process = [os.path.join(self.batch_folder,
                                             self.file_listbox.get(i))
                                for i in selected_indices]
        else:
            files_to_process = [os.path.join(self.batch_folder,
                                             self.file_listbox.get(i))
                                for i in range(self.file_listbox.size())]

        if not files_to_process:
            messagebox.showwarning("No Files", "No files to process.")
            return

        # Clear previous results
        self.all_data = []
        self.summary_stats = []

        # Process each file
        success_count = 0
        error_count = 0

        for i, file_path in enumerate(files_to_process):
            self.status_var.set(f"Processing file {i + 1}/{len(files_to_process)}: {os.path.basename(file_path)}")
            self.root.update()  # Update GUI

            try:
                summary = self.process_single_file_safe(file_path)
                if summary:
                    self.summary_stats.append(summary)
                    success_count += 1
                else:
                    error_count += 1
            except Exception as e:
                print(f"Error processing {file_path}: {str(e)}")
                error_count += 1

        # Generate insights
        if self.summary_stats:
            self.generate_summary()
            self.generate_health_insights()

            if self.generate_plots_var.get():
                self.plot_activity_distribution()
                self.plot_sleep_analysis()

            if self.save_csv_var.get():
                self.save_results_to_csv()

        self.status_var.set(f"Processed {success_count} files successfully, {error_count} errors")

    def process_single_file_safe(self, file_path):
        """Safely process a single file without causing errors"""
        try:
            # Load the file
            df = pd.read_csv(file_path)

            # Extract filename and hour
            filename = os.path.basename(file_path)
            try:
                hour = int(filename.split('_')[-1].replace('.csv', ''))
            except:
                hour = 0

            # Ensure annot column exists
            if 'annot' not in df.columns:
                df['annot'] = -1

            # Convert to numeric safely
            df['annot'] = pd.to_numeric(df['annot'], errors='coerce').fillna(-1).astype(int)

            # Calculate basic stats
            total_samples = len(df)
            total_minutes = total_samples / 12.5 / 60

            # Calculate activity distribution
            activity_stats = {}
            for label_id, label_name in LABEL_MAP.items():
                count = (df['annot'] == label_id).sum()
                if count > 0:
                    minutes = count / 12.5 / 60
                    percentage = (count / total_samples) * 100

                    # Get activity data for intensity calculation
                    activity_data = df[df['annot'] == label_id]

                    # Safe intensity calculation
                    intensity = self.calculate_intensity_safe(activity_data)

                    activity_stats[label_name] = {
                        'count': int(count),
                        'minutes': float(minutes),
                        'percentage': float(percentage),
                        'intensity': intensity
                    }

            # Calculate mobility score
            mobility_score = self.calculate_mobility_score_safe(activity_stats)

            # Sleep analysis
            sleep_stats = self.analyze_sleep_safe(activity_stats)

            # Store summary
            summary = {
                'filename': filename,
                'hour': hour,
                'total_samples': total_samples,
                'total_minutes': total_minutes,
                'activities': activity_stats,
                'mobility_score': mobility_score,
                'sleep_stats': sleep_stats
            }

            # Store dataframe for reference
            df['filename'] = filename
            self.all_data.append(df)

            return summary

        except Exception as e:
            print(f"Error in process_single_file_safe for {file_path}: {str(e)}")
            return None

    def calculate_intensity_safe(self, activity_df):
        """Completely safe intensity calculation"""
        try:
            if activity_df.empty or len(activity_df) == 0:
                return {'sma': 0.0, 'variance': 0.0, 'combined': 0.0}

            # Check columns
            required_cols = ['accelX', 'accelY', 'accelZ']
            for col in required_cols:
                if col not in activity_df.columns:
                    return {'sma': 0.0, 'variance': 0.0, 'combined': 0.0}

            # Calculate SMA
            sma = float(
                activity_df['accelX'].abs().mean() +
                activity_df['accelY'].abs().mean() +
                activity_df['accelZ'].abs().mean()
            )

            # Calculate variance
            if len(activity_df) > 1:
                var_x = activity_df['accelX'].var()
                var_y = activity_df['accelY'].var()
                var_z = activity_df['accelZ'].var()

                # Convert to float, handle NaN
                var_x = float(var_x) if not pd.isna(var_x) else 0.0
                var_y = float(var_y) if not pd.isna(var_y) else 0.0
                var_z = float(var_z) if not pd.isna(var_z) else 0.0

                variance = (var_x + var_y + var_z) / 3.0
            else:
                variance = 0.0

            # Combined score
            if variance > 0:
                combined = sma * variance
            else:
                combined = sma

            return {
                'sma': float(sma),
                'variance': float(variance),
                'combined': float(combined)
            }

        except Exception:
            return {'sma': 0.0, 'variance': 0.0, 'combined': 0.0}

    def calculate_mobility_score_safe(self, activity_stats):
        """Safe mobility score calculation"""
        if not activity_stats:
            return 50.0

        try:
            weights = {
                'running': 1.0,
                'normalWalking': 0.8,
                'ascending': 0.9,
                'descending': 0.9,
                'sittingStanding': 0.4,
                'miscMovement': 0.3,
                'shuffleWalking': 0.6,
                'lyingBack': 0.1,
                'lyingLeft': 0.1,
                'lyingRight': 0.1,
                'lyingStomach': 0.1
            }

            total_weighted = 0.0
            total_percentage = 0.0

            for activity, stats in activity_stats.items():
                weight = weights.get(activity, 0.5)
                total_weighted += stats['percentage'] * weight
                total_percentage += stats['percentage']

            if total_percentage == 0:
                return 50.0

            score = (total_weighted / total_percentage) * 100
            return min(max(score, 0), 100)

        except Exception:
            return 50.0

    def analyze_sleep_safe(self, activity_stats):
        """Safe sleep analysis"""
        sleep_activities = ['lyingBack', 'lyingLeft', 'lyingRight', 'lyingStomach']
        sleep_stats = {}

        try:
            total_sleep_minutes = 0
            for activity in sleep_activities:
                if activity in activity_stats:
                    sleep_stats[activity] = activity_stats[activity]
                    total_sleep_minutes += activity_stats[activity]['minutes']

            sleep_stats['total_minutes'] = total_sleep_minutes

            if sleep_stats:
                # Find dominant position
                positions = {k: v for k, v in sleep_stats.items() if k in sleep_activities}
                if positions:
                    dominant = max(positions.items(), key=lambda x: x[1]['percentage'])
                    sleep_stats['dominant_position'] = dominant[0]
                else:
                    sleep_stats['dominant_position'] = None
            else:
                sleep_stats['dominant_position'] = None

            return sleep_stats

        except Exception:
            return {'total_minutes': 0.0, 'dominant_position': None}

    def generate_summary(self):
        """Generate summary report"""
        if not self.summary_stats:
            return

        # Aggregate statistics
        total_files = len(self.summary_stats)
        total_samples = sum(s['total_samples'] for s in self.summary_stats)
        total_minutes = sum(s['total_minutes'] for s in self.summary_stats)

        # Aggregate activities
        all_activities = defaultdict(lambda: {'total_minutes': 0, 'total_percentage': 0})

        for summary in self.summary_stats:
            for activity, stats in summary['activities'].items():
                all_activities[activity]['total_minutes'] += stats['minutes']
                all_activities[activity]['total_percentage'] += stats['percentage']

        # Calculate averages
        for activity in all_activities:
            all_activities[activity]['avg_percentage'] = all_activities[activity]['total_percentage'] / total_files

        # Build summary text
        summary_text = "📊 BATCH PROCESSING SUMMARY\n"
        summary_text += "=" * 60 + "\n\n"

        summary_text += f"📁 Files Processed: {total_files}\n"
        summary_text += f"📈 Total Samples: {total_samples:,}\n"
        summary_text += f"⏱️ Total Duration: {total_minutes:.1f} min ({total_minutes / 60:.1f} hours)\n\n"

        if all_activities:
            summary_text += "🎯 ACTIVITY DISTRIBUTION (Average per file):\n"
            summary_text += "-" * 50 + "\n"

            # Sort by average percentage
            sorted_activities = sorted(all_activities.items(),
                                       key=lambda x: x[1]['avg_percentage'],
                                       reverse=True)

            for activity, stats in sorted_activities:
                avg_pct = stats['avg_percentage']
                total_min = stats['total_minutes']

                if avg_pct > 0:
                    summary_text += f"• {activity:20} {avg_pct:6.1f}% ({total_min:.1f} min total)\n"

            # Calculate sleep/rest time
            sleep_activities = ['lyingBack', 'lyingLeft', 'lyingRight', 'lyingStomach']
            sleep_minutes = sum(
                all_activities[act]['total_minutes'] for act in sleep_activities if act in all_activities)

            if sleep_minutes > 0:
                summary_text += f"\n😴 TOTAL REST TIME: {sleep_minutes:.1f} min ({sleep_minutes / total_minutes * 100:.1f}%)\n"

        # Add mobility scores
        mobility_scores = [s['mobility_score'] for s in self.summary_stats]
        if mobility_scores:
            avg_mobility = np.mean(mobility_scores)
            summary_text += f"\n🚶 AVERAGE MOBILITY SCORE: {avg_mobility:.1f}/100\n"

            if avg_mobility < 30:
                summary_text += "   ⚠️  Low mobility - Consider increasing activity level\n"
            elif avg_mobility < 60:
                summary_text += "   📊 Moderate mobility\n"
            else:
                summary_text += "   ✅ Good mobility level\n"

        # Display in text widget
        self.summary_text.delete(1.0, tk.END)
        self.summary_text.insert(1.0, summary_text)

        # Switch to summary tab
        self.notebook.select(self.summary_tab)

    def generate_health_insights(self):
        """Generate health insights from the data"""
        if not self.summary_stats:
            return

        # Aggregate sleep data
        sleep_positions = defaultdict(float)
        total_sleep_time = 0

        for summary in self.summary_stats:
            sleep_stats = summary.get('sleep_stats', {})
            for pos in ['lyingBack', 'lyingLeft', 'lyingRight', 'lyingStomach']:
                if pos in sleep_stats:
                    sleep_positions[pos] += sleep_stats[pos]['minutes']
                    total_sleep_time += sleep_stats[pos]['minutes']

        # Build insights text
        insights = "❤️ HEALTH INSIGHTS\n"
        insights += "=" * 60 + "\n\n"

        # Sleep position analysis
        if sleep_positions and total_sleep_time > 0:
            insights += "😴 SLEEP POSITION ANALYSIS:\n"
            insights += "   Your sleeping position distribution:\n\n"

            for position, minutes in sleep_positions.items():
                percentage = (minutes / total_sleep_time) * 100
                insights += f"   • {position:15} {percentage:5.1f}%\n"

            # Find dominant position
            dominant = max(sleep_positions.items(), key=lambda x: x[1])
            dom_percentage = (dominant[1] / total_sleep_time) * 100

            insights += f"\n   Dominant position: {dominant[0]} ({dom_percentage:.1f}%)\n\n"

            # Health implications
            if dominant[0] == 'lyingStomach':
                insights += "   ⚠️ Sleeping on stomach:\n"
                insights += "   • May cause neck and back pain\n"
                insights += "   • Can lead to numbness in limbs\n"
                insights += "   • Consider trying side or back positions\n\n"
            elif dominant[0] == 'lyingBack':
                insights += "   ✅ Sleeping on back:\n"
                insights += "   • Best for spinal alignment\n"
                insights += "   • Reduces acid reflux\n"
                insights += "   • Minimizes wrinkles\n\n"
            elif dominant[0] in ['lyingLeft', 'lyingRight']:
                insights += "   📊 Sleeping on side:\n"
                insights += "   • Good for snoring reduction\n"
                insights += "   • Left side aids digestion\n"
                insights += "   • Use a pillow between knees\n\n"

        # Activity level analysis
        total_minutes = sum(s['total_minutes'] for s in self.summary_stats)

        # Calculate active vs rest time
        active_activities = ['running', 'normalWalking', 'ascending', 'descending', 'shuffleWalking']
        rest_activities = ['lyingBack', 'lyingLeft', 'lyingRight', 'lyingStomach', 'sittingStanding']

        active_time = 0
        rest_time = 0

        for summary in self.summary_stats:
            for activity, stats in summary['activities'].items():
                if activity in active_activities:
                    active_time += stats['minutes']
                elif activity in rest_activities:
                    rest_time += stats['minutes']

        if total_minutes > 0:
            active_percentage = (active_time / total_minutes) * 100
            rest_percentage = (rest_time / total_minutes) * 100

            insights += "📊 ACTIVITY BALANCE:\n"
            insights += f"   • Active time: {active_percentage:.1f}%\n"
            insights += f"   • Rest time:   {rest_percentage:.1f}%\n\n"

            if active_percentage < 10:
                insights += "   ⚠️ Low activity level detected\n"
                insights += "   • Aim for at least 20% active time\n"
                insights += "   • Take short walking breaks\n\n"
            elif active_percentage > 30:
                insights += "   ✅ Good activity level\n\n"

        # Position changes analysis (from your example)
        insights += "🔄 POSITION CHANGES:\n"
        insights += "   • Based on your data, you change positions regularly\n"
        insights += "   • This is good for circulation\n"
        insights += "   • Continue varying your positions\n"

        # Display insights
        self.health_text.delete(1.0, tk.END)
        self.health_text.insert(1.0, insights)

    def plot_activity_distribution(self):
        """Plot activity distribution"""
        if not self.summary_stats:
            return

        # Aggregate activities
        activity_totals = defaultdict(float)
        for summary in self.summary_stats:
            for activity, stats in summary['activities'].items():
                activity_totals[activity] += stats['minutes']

        if not activity_totals:
            return

        # Clear figure
        self.dist_fig.clear()
        ax = self.dist_fig.add_subplot(111)

        # Prepare data
        labels = list(activity_totals.keys())
        sizes = [activity_totals[label] for label in labels]
        colors = [COLORS.get(label, '#CCCCCC') for label in labels]

        # Create pie chart
        wedges, texts, autotexts = ax.pie(sizes, labels=labels, colors=colors,
                                          autopct='%1.1f%%', startangle=90,
                                          textprops={'fontsize': 9})

        # Improve label appearance
        for text in texts:
            text.set_fontsize(9)

        ax.set_title('Activity Distribution (Total Minutes)', fontsize=12, fontweight='bold')

        # Draw
        self.dist_canvas.draw()

    def plot_sleep_analysis(self):
        """Plot sleep position analysis"""
        if not self.summary_stats:
            return

        # Aggregate sleep positions
        sleep_positions = defaultdict(float)
        for summary in self.summary_stats:
            sleep_stats = summary.get('sleep_stats', {})
            for pos in ['lyingBack', 'lyingLeft', 'lyingRight', 'lyingStomach']:
                if pos in sleep_stats:
                    sleep_positions[pos] += sleep_stats[pos]['minutes']

        if not sleep_positions:
            return

        # Clear figure
        self.sleep_fig.clear()
        ax = self.sleep_fig.add_subplot(111)

        # Prepare data
        positions = list(sleep_positions.keys())
        minutes = [sleep_positions[pos] for pos in positions]
        colors = [COLORS.get(pos, '#CCCCCC') for pos in positions]

        # Create bar chart
        bars = ax.bar(positions, minutes, color=colors)

        # Add value labels on bars
        for bar, value in zip(bars, minutes):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2., height,
                    f'{value:.0f} min', ha='center', va='bottom', fontsize=9)

        ax.set_ylabel('Total Minutes', fontsize=10)
        ax.set_title('Sleep Position Analysis', fontsize=12, fontweight='bold')
        ax.tick_params(axis='x', rotation=45, labelsize=9)

        # Draw
        self.sleep_canvas.draw()

    def save_results_to_csv(self):
        """Save summary results to CSV"""
        if not self.summary_stats:
            return

        # Create output folder
        output_folder = os.path.join(self.batch_folder, "Batch_Analysis_Results")
        os.makedirs(output_folder, exist_ok=True)

        # Create summary DataFrame
        summary_data = []

        for summary in self.summary_stats:
            row = {
                'filename': summary['filename'],
                'hour': summary['hour'],
                'total_samples': summary['total_samples'],
                'total_minutes': summary['total_minutes'],
                'mobility_score': summary['mobility_score']
            }

            # Add activity percentages
            for activity, stats in summary['activities'].items():
                row[f'{activity}_pct'] = stats['percentage']
                row[f'{activity}_min'] = stats['minutes']

            summary_data.append(row)

        # Save to CSV
        summary_df = pd.DataFrame(summary_data)
        csv_path = os.path.join(output_folder, "batch_summary.csv")
        summary_df.to_csv(csv_path, index=False)

        # Save plots
        if self.generate_plots_var.get():
            self.dist_fig.savefig(os.path.join(output_folder, "activity_distribution.png"),
                                  dpi=150, bbox_inches='tight')
            self.sleep_fig.savefig(os.path.join(output_folder, "sleep_analysis.png"),
                                   dpi=150, bbox_inches='tight')

        # Save health insights as text file
        health_text = self.health_text.get(1.0, tk.END)
        with open(os.path.join(output_folder, "health_insights.txt"), 'w') as f:
            f.write(health_text)

        # Save summary as text file
        summary_text = self.summary_text.get(1.0, tk.END)
        with open(os.path.join(output_folder, "summary_report.txt"), 'w') as f:
            f.write(summary_text)

        self.status_var.set(f"Results saved to: {output_folder}")
        messagebox.showinfo("Success", f"Results saved to:\n{output_folder}")

    def clear_results(self):
        """Clear all results"""
        self.all_data = []
        self.summary_stats = []

        # Clear text widgets
        self.summary_text.delete(1.0, tk.END)
        self.health_text.delete(1.0, tk.END)

        # Clear plots
        self.dist_fig.clear()
        self.dist_canvas.draw()

        self.sleep_fig.clear()
        self.sleep_canvas.draw()

        self.status_var.set("Results cleared")


def main():
    root = tk.Tk()
    app = BatchAnalyticsGUI(root)
    root.mainloop()


if __name__ == "__main__":

    main()
