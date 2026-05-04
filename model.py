from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split


@dataclass
class LikesRegressionModel:
    model: LinearRegression = field(default_factory=LinearRegression)
    feature_importance_: pd.Series | None = None

    def _prepare_features(self, data_frame: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series, list[str]]:
        feature_columns = [
            "comments",
            "shares",
            "saves",
            "caption_length",
            "hashtag_count",
            "hour",
            "day_of_week",
        ]
        features = data_frame[feature_columns].copy()
        target = data_frame["likes"].copy()
        return features, target, feature_columns

    def train_and_evaluate(
        self,
        data_frame: pd.DataFrame,
        test_size: float = 0.2,
        random_state: int = 42,
    ) -> dict[str, float]:
        features, target, feature_columns = self._prepare_features(data_frame)

        x_train, x_test, y_train, y_test = train_test_split(
            features,
            target,
            test_size=test_size,
            random_state=random_state,
        )

        self.model.fit(x_train, y_train)
        predictions = self.model.predict(x_test)

        mae = mean_absolute_error(y_test, predictions)
        rmse = np.sqrt(mean_squared_error(y_test, predictions))
        r2 = r2_score(y_test, predictions)

        self.feature_importance_ = (
            pd.Series(self.model.coef_, index=feature_columns)
            .sort_values(key=lambda values: values.abs(), ascending=False)
        )

        return {
            "MAE": float(mae),
            "RMSE": float(rmse),
            "R2": float(r2),
        }