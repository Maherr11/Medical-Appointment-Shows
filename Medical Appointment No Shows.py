import pandas as pd
import plotly.express as px
from plotly.subplots import make_subplots
import plotly.graph_objects as go
from dash import dcc
import dash_mantine_components as dmc
import dash

df = pd.read_csv(r'D:\Python Projects\Dash\KaggleV2-May-2016.csv')

df['ScheduledDay'] = pd.to_datetime(df['ScheduledDay']).dt.date
df['AppointmentDay'] = pd.to_datetime(df['AppointmentDay']).dt.date
df['ScheduledDay'] = pd.to_datetime(df['ScheduledDay'])
df['AppointmentDay'] = pd.to_datetime(df['AppointmentDay'])
df['days_diff'] = (df['AppointmentDay'] - df['ScheduledDay']).dt.days
df['appointment_dayofweek'] = pd.to_datetime(df['AppointmentDay']).dt.day_name()

df = df[df['Age'] >= 0]
df['Show'] = df['No-show'].map({'No': 'Yes', 'Yes': 'No'})


no_show_counts = df['Show'].value_counts()
fig1 = px.pie(names=no_show_counts.index,
              values=no_show_counts.values,
              title='Show vs No-Show',
              hole=0.4)

grouped = df.groupby(['Gender', 'Show']).size().reset_index(name='count')
fig2 = px.bar(grouped, x='Gender', y='count', color='Show', barmode='group',
              title='Show vs No-Show by Gender')

fig3 = px.histogram(df, x='Age', color='Show', barmode='overlay', nbins=50,
                    title='Age Distribution by Attendance')

fig4 = px.histogram(df, x='appointment_dayofweek', color='Show',
                    category_orders={'appointment_dayofweek': ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']},
                    barmode='group', title='Attendance by Day of the Week')

fig5 = px.histogram(df[df['days_diff'] < 60], x='days_diff', color='Show',
                    barmode='overlay', title='Effect of Scheduling Gap on Attendance',
                    labels={'days_diff': 'Days Between Scheduling and Appointment'})

stats = df.groupby(['Neighbourhood', 'Show']).size().reset_index(name='count')
fig6 = px.bar(stats, x='Neighbourhood', y='count', color='Show', barmode='group',
              title='Attendance by Neighborhood')
fig6.update_layout(xaxis_tickangle=-45)

df['Handcap'] = df['Handcap'].apply(lambda x: 1 if int(x) > 0 else 0)
chronic_cols = ['Hipertension', 'Diabetes', 'Alcoholism', 'Handcap']
fig7 = make_subplots(rows=2, cols=2, subplot_titles=[f'{col} Attendance' for col in chronic_cols])

row, col = 1, 1
for condition in chronic_cols:
    temp = df.groupby([condition, 'Show']).size().reset_index(name='count')
    for show_value in temp['Show'].unique():
        sub_df = temp[temp['Show'] == show_value]
        fig7.add_trace(
            go.Bar(
                x=sub_df[condition],
                y=sub_df['count'],
                name=show_value,
                showlegend=(row == 1 and col == 1)
            ),
            row=row, col=col
        )
    col += 1
    if col > 2:
        col = 1
        row += 1
fig7.update_layout(height=700, width=900,
                   title_text="Attendance by Chronic Conditions (Grouped Bars)",
                   barmode='group')

app = dash.Dash(__name__)

app.layout = dmc.MantineProvider(
    children=dmc.Container(
        [
            dmc.Title("Medical Appointment Dashboard", order=1, ta="center", mb=30),

            dmc.SimpleGrid(
                cols=3,
                spacing="lg",
                children=[
                    dmc.Card(
                        children=[
                            dmc.Title("Attendance by Gender", order=4),
                            dcc.Graph(figure=fig1)
                        ],
                        withBorder=True,
                        shadow="sm",
                        radius="md",
                        p="md",
                    ),
                    dmc.Card(
                        children=[
                            dmc.Title("Attendance by Age Group", order=4),
                            dcc.Graph(figure=fig2)
                        ],
                        withBorder=True,
                        shadow="sm",
                        radius="md",
                        p="md",
                    ),
                    dmc.Card(
                        children=[
                            dmc.Title("Attendance by Day of the Week", order=4),
                            dcc.Graph(figure=fig3)
                        ],
                        withBorder=True,
                        shadow="sm",
                        radius="md",
                        p="md",
                    ),
                ],
            ),
            dmc.SimpleGrid(
                cols=3,
                spacing="lg",
                mt=30,
                children=[
                    dmc.Card(
                        children=[
                            dmc.Title("Gap Between Scheduling & Appointment", order=4),
                            dcc.Graph(figure=fig4)
                        ],
                        withBorder=True,
                        shadow="sm",
                        radius="md",
                        p="md",
                    ),
                    dmc.Card(
                        children=[
                            dmc.Title("Attendance by Neighbourhood", order=4),
                            dcc.Graph(figure=fig5)
                        ],
                        withBorder=True,
                        shadow="sm",
                        radius="md",
                        p="md",
                    ),
                    dmc.Card(
                        children=[
                            dmc.Title("Attendance by Chronic Diseases", order=4),
                            dcc.Graph(figure=fig6)
                        ],
                        withBorder=True,
                        shadow="sm",
                        radius="md",
                        p="md",
                    ),
                ],
            ),

            dmc.SimpleGrid(
                cols=1,
                spacing="lg",
                mt=30,
                children=[
                    dmc.Card(
                        children=[
                            dmc.Title("Other Analysis", order=4),
                            dcc.Graph(figure=fig7)
                        ],
                        withBorder=True,
                        shadow="sm",
                        radius="md",
                        p="md",
                    )
                ],
            ),
        ],
        fluid=True,
    )
)

if __name__ == "__main__":
    app.run(debug=True)
