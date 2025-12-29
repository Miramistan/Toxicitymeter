import pandas as pd

class ThresholdManager:
    def __init__(self, csv_file: str):
        self.csv_file = csv_file
        self.__thresholds_dataframe = pd.read_csv(csv_file)

    def update_threshold(self, chat_id: int, new_threshold: float) -> bool:
        """Обновляет/добавляет threshold, сохраняет"""

        # Проверка наличия chat_id
        if chat_id in self.__thresholds_dataframe['chat_id'].values:

            # Обновление threshold в искомом chat_id
            threshold_chat_id = self.__thresholds_dataframe['chat_id'] == chat_id
            self.__thresholds_dataframe.loc[threshold_chat_id, 'threshold'] = new_threshold

        else:
            # Создание новой строки и добавление к threshold_dataframe
            new_row = pd.DataFrame({'chat_id': [chat_id], 'threshold': [new_threshold]})
            self.__thresholds_dataframe = pd.concat([self.__thresholds_dataframe, new_row], ignore_index=True)

        # Сохранение
        self.__thresholds_dataframe.to_csv(self.csv_file, index=False)
        return True

    def get_threshold(self, chat_id: int) -> float | None:
        """Читает threshold для chat_id"""

        try:
            threshold_chat_id = self.__thresholds_dataframe['chat_id'] == chat_id
            threshold = self.__thresholds_dataframe[threshold_chat_id]['threshold'].iloc[0]
            return float(threshold)
        except IndexError:
            return None

    def is_chat_id_exists(self, chat_id: int) -> bool:
        """Проверяет, есть ли данный chat_id в базе данных"""

        return chat_id in self.__thresholds_dataframe['chat_id'].values



