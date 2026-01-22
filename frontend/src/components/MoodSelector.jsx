const moodIcons = {
  happy: '😊',
  sad: '😢',
  energetic: '⚡',
  calm: '🧘',
  romantic: '💕',
  study: '📚',
  sleep: '😴',
  gym: '💪',
  chill: '🌊',
};

const moodDescriptions = {
  happy: 'Feel Good Vibes',
  sad: 'Emotional & Reflective',
  energetic: 'High Energy Boost',
  calm: 'Peace & Tranquility',
  romantic: 'Love & Romance',
  study: 'Focus & Concentration',
  sleep: 'Relax & Unwind',
  gym: 'Workout Power',
  chill: 'Laid Back Vibes',
};

function MoodSelector({ moods, selectedMood, onSelectMood }) {
  // Demo mode - show all moods
  const isDemoMode = !moods || moods === null;
  
  const moodsToShow = isDemoMode 
    ? ['happy', 'sad', 'energetic', 'calm', 'romantic']
    : Object.keys(moods.moods || {});

  return (
    <div className="mood-selector">
      {moodsToShow.map((mood) => {
        const count = isDemoMode ? Math.floor(Math.random() * 20) + 10 : (moods.moods[mood] || 0);
        
        return (
          <div
            key={mood}
            className={`mood-card ${selectedMood === mood ? 'selected' : ''}`}
            onClick={() => onSelectMood(mood)}
          >
            <div className="mood-icon">{moodIcons[mood]}</div>
            <h3>{mood.charAt(0).toUpperCase() + mood.slice(1)}</h3>
            <p style={{ fontSize: '13px', opacity: 0.8, marginBottom: '5px' }}>
              {moodDescriptions[mood]}
            </p>
            <div className="count">{count} songs</div>
          </div>
        );
      })}
    </div>
  );
}

export default MoodSelector;
