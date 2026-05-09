import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

class ChartGenerator:
    
    def __init__(self):
        self.color_scheme = px.colors.qualitative.Set2
    
    def should_generate_chart(self, df):
        if df is None or len(df) == 0:
            return False
        if len(df) > 1000:
            return False
        if len(df.columns) < 2:
            return False
        return True
    
    def detect_chart_type(self, df):
        if len(df.columns) == 1:
            return 'metric'
        
        numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns
        
        if len(numeric_cols) == 0:
            return None
        
        date_cols = []
        for col in df.columns:
            if df[col].dtype == 'object':
                try:
                    pd.to_datetime(df[col])
                    date_cols.append(col)
                except:
                    pass
        
        if len(date_cols) > 0 and len(numeric_cols) > 0:
            return 'line'
        
        if len(df) <= 10 and len(numeric_cols) == 1:
            return 'bar'
        
        if len(df) <= 6 and len(numeric_cols) == 1:
            categorical_col = [col for col in df.columns if col not in numeric_cols][0]
            if 'percentage' in categorical_col.lower() or 'percent' in categorical_col.lower():
                return 'pie'
            return 'pie'
        
        if len(df) <= 15 and len(numeric_cols) == 1:
            return 'bar'
        
        if len(numeric_cols) == 2:
            return 'scatter'
        
        return 'bar'
    
    def generate_chart(self, df, question=""):
        if not self.should_generate_chart(df):
            return None
        
        chart_type = self.detect_chart_type(df)
        
        if chart_type is None:
            return None
        
        try:
            if chart_type == 'metric':
                return self.create_metric(df)
            elif chart_type == 'line':
                return self.create_line_chart(df)
            elif chart_type == 'bar':
                return self.create_bar_chart(df)
            elif chart_type == 'pie':
                return self.create_pie_chart(df)
            elif chart_type == 'scatter':
                return self.create_scatter_chart(df)
            else:
                return None
        except Exception as e:
            return None
    
    def create_metric(self, df):
        value = df.iloc[0, 0]
        
        fig = go.Figure()
        
        fig.add_trace(go.Indicator(
            mode="number",
            value=value,
            domain={'x': [0, 1], 'y': [0, 1]},
            number={'font': {'size': 60}}
        ))
        
        fig.update_layout(
            height=200,
            margin=dict(l=20, r=20, t=20, b=20)
        )
        
        return fig
    
    def create_line_chart(self, df):
        numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns
        x_col = df.columns[0]
        y_col = numeric_cols[0]
        
        fig = px.line(
            df,
            x=x_col,
            y=y_col,
            markers=True,
            color_discrete_sequence=self.color_scheme
        )
        
        fig.update_layout(
            xaxis_title=x_col.replace('_', ' ').title(),
            yaxis_title=y_col.replace('_', ' ').title(),
            hovermode='x unified',
            height=400
        )
        
        return fig
    
    def create_bar_chart(self, df):
        numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns
        
        if len(numeric_cols) == 0:
            return None
        
        x_col = [col for col in df.columns if col not in numeric_cols][0]
        y_col = numeric_cols[0]
        
        fig = px.bar(
            df,
            x=x_col,
            y=y_col,
            color_discrete_sequence=self.color_scheme
        )
        
        fig.update_layout(
            xaxis_title=x_col.replace('_', ' ').title(),
            yaxis_title=y_col.replace('_', ' ').title(),
            height=400
        )
        
        fig.update_traces(hovertemplate='%{x}<br>%{y:,.2f}')
        
        return fig
    
    def create_pie_chart(self, df):
        numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns
        
        if len(numeric_cols) == 0:
            return None
        
        label_col = [col for col in df.columns if col not in numeric_cols][0]
        value_col = numeric_cols[0]
        
        fig = px.pie(
            df,
            names=label_col,
            values=value_col,
            color_discrete_sequence=self.color_scheme
        )
        
        fig.update_traces(
            textposition='inside',
            textinfo='percent+label',
            hovertemplate='%{label}<br>%{value:,.0f}<br>%{percent}'
        )
        
        fig.update_layout(height=400)
        
        return fig
    
    def create_scatter_chart(self, df):
        numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns
        
        if len(numeric_cols) < 2:
            return None
        
        x_col = numeric_cols[0]
        y_col = numeric_cols[1]
        
        fig = px.scatter(
            df,
            x=x_col,
            y=y_col,
            color_discrete_sequence=self.color_scheme
        )
        
        fig.update_layout(
            xaxis_title=x_col.replace('_', ' ').title(),
            yaxis_title=y_col.replace('_', ' ').title(),
            height=400
        )
        
        return fig