docker start kafka qdrant
sleep 5
trap 'kill $(jobs -p) 2>/dev/null' EXIT
python consumers/government_storage.py &
python producers/producer_nyc.py &
python producers/producer_openpublica.py &
python -m streamlit run app/streamlit_app.py
