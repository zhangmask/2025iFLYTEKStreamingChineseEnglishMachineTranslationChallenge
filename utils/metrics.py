# -*- coding: utf-8 -*-
"""
性能指标计算器

实现BLEU分数、延迟计算和综合评分等指标
"""

import time
import math
import logging
from typing import List, Dict, Any, Tuple, Optional
from collections import Counter, defaultdict
import re

class MetricsCalculator:
    """性能指标计算器
    
    提供BLEU分数、延迟、综合评分等指标的计算功能
    """
    
    def __init__(self, lambda_weight: float = 0.7):
        """
        初始化指标计算器
        
        Args:
            lambda_weight: BLEU和延迟的权重平衡参数
        """
        self.lambda_weight = lambda_weight
        self.logger = logging.getLogger(__name__)
        
        # 性能历史记录
        self.bleu_history = []
        self.latency_history = []
        self.score_history = []
    
    def calculate_bleu(self, predictions: List[str], references: List[str], 
                      max_n: int = 4) -> float:
        """计算BLEU分数
        
        Args:
            predictions: 预测翻译列表
            references: 参考翻译列表
            max_n: 最大n-gram长度
            
        Returns:
            BLEU分数 (0-100)
        """
        if len(predictions) != len(references):
            self.logger.warning(f"Predictions and references length mismatch: {len(predictions)} vs {len(references)}")
            min_len = min(len(predictions), len(references))
            predictions = predictions[:min_len]
            references = references[:min_len]
        
        if not predictions or not references:
            return 0.0
        
        # 计算corpus-level BLEU
        total_score = 0.0
        
        for pred, ref in zip(predictions, references):
            sentence_bleu = self._calculate_sentence_bleu(pred, ref, max_n)
            total_score += sentence_bleu
        
        corpus_bleu = total_score / len(predictions)
        
        # 记录历史
        self.bleu_history.append(corpus_bleu)
        
        return corpus_bleu
    
    def _calculate_sentence_bleu(self, prediction: str, reference: str, 
                                max_n: int = 4) -> float:
        """计算单句BLEU分数
        
        Args:
            prediction: 预测翻译
            reference: 参考翻译
            max_n: 最大n-gram长度
            
        Returns:
            句子级BLEU分数
        """
        # 预处理文本
        pred_tokens = self._tokenize(prediction)
        ref_tokens = self._tokenize(reference)
        
        if not pred_tokens or not ref_tokens:
            return 0.0
        
        # 计算brevity penalty
        bp = self._calculate_brevity_penalty(pred_tokens, ref_tokens)
        
        # 计算n-gram精度
        precisions = []
        for n in range(1, max_n + 1):
            precision = self._calculate_ngram_precision(pred_tokens, ref_tokens, n)
            precisions.append(precision)
        
        # 计算几何平均
        if any(p == 0 for p in precisions):
            return 0.0
        
        log_precision_sum = sum(math.log(p) for p in precisions)
        geometric_mean = math.exp(log_precision_sum / len(precisions))
        
        bleu_score = bp * geometric_mean * 100  # 转换为0-100范围
        
        return bleu_score
    
    def _tokenize(self, text: str) -> List[str]:
        """文本分词
        
        Args:
            text: 输入文本
            
        Returns:
            分词结果
        """
        # 简单的分词实现
        text = text.lower().strip()
        # 处理标点符号
        text = re.sub(r'([.!?,:;])', r' \1 ', text)
        tokens = text.split()
        return [token for token in tokens if token.strip()]
    
    def _calculate_brevity_penalty(self, pred_tokens: List[str], 
                                  ref_tokens: List[str]) -> float:
        """计算简洁性惩罚
        
        Args:
            pred_tokens: 预测分词
            ref_tokens: 参考分词
            
        Returns:
            简洁性惩罚值
        """
        pred_len = len(pred_tokens)
        ref_len = len(ref_tokens)
        
        if pred_len >= ref_len:
            return 1.0
        else:
            return math.exp(1 - ref_len / pred_len)
    
    def _calculate_ngram_precision(self, pred_tokens: List[str], 
                                  ref_tokens: List[str], n: int) -> float:
        """计算n-gram精度
        
        Args:
            pred_tokens: 预测分词
            ref_tokens: 参考分词
            n: n-gram长度
            
        Returns:
            n-gram精度
        """
        if len(pred_tokens) < n:
            return 0.0
        
        # 生成n-grams
        pred_ngrams = self._get_ngrams(pred_tokens, n)
        ref_ngrams = self._get_ngrams(ref_tokens, n)
        
        if not pred_ngrams:
            return 0.0
        
        # 计算匹配的n-grams
        pred_counter = Counter(pred_ngrams)
        ref_counter = Counter(ref_ngrams)
        
        matches = 0
        for ngram, count in pred_counter.items():
            matches += min(count, ref_counter.get(ngram, 0))
        
        precision = matches / len(pred_ngrams)
        return precision
    
    def _get_ngrams(self, tokens: List[str], n: int) -> List[Tuple[str, ...]]:
        """生成n-grams
        
        Args:
            tokens: 分词列表
            n: n-gram长度
            
        Returns:
            n-grams列表
        """
        ngrams = []
        for i in range(len(tokens) - n + 1):
            ngram = tuple(tokens[i:i + n])
            ngrams.append(ngram)
        return ngrams
    
    def calculate_latency_metrics(self, latencies: List[float]) -> Dict[str, float]:
        """计算延迟指标
        
        Args:
            latencies: 延迟时间列表（毫秒）
            
        Returns:
            延迟指标字典
        """
        if not latencies:
            return {
                'avg_latency': 0.0,
                'max_latency': 0.0,
                'min_latency': 0.0,
                'p95_latency': 0.0,
                'p99_latency': 0.0
            }
        
        sorted_latencies = sorted(latencies)
        n = len(sorted_latencies)
        
        metrics = {
            'avg_latency': sum(latencies) / n,
            'max_latency': max(latencies),
            'min_latency': min(latencies),
            'p95_latency': sorted_latencies[int(0.95 * n)],
            'p99_latency': sorted_latencies[int(0.99 * n)]
        }
        
        # 记录历史
        self.latency_history.extend(latencies)
        
        return metrics
    
    def calculate_total_score(self, bleu_score: float, avg_latency: float, 
                             target_latency: float = 1000.0) -> float:
        """计算综合得分
        
        Args:
            bleu_score: BLEU分数
            avg_latency: 平均延迟（毫秒）
            target_latency: 目标延迟（毫秒）
            
        Returns:
            综合得分
        """
        # 延迟惩罚计算
        if avg_latency <= target_latency:
            latency_penalty = 1.0
        else:
            # 超过目标延迟时的惩罚
            latency_penalty = target_latency / avg_latency
        
        # 综合得分计算
        total_score = self.lambda_weight * bleu_score + (1 - self.lambda_weight) * latency_penalty * 100
        
        # 记录历史
        self.score_history.append(total_score)
        
        return total_score
    
    def calculate_streaming_metrics(self, translations: List[str], 
                                   references: List[str],
                                   latencies: List[float]) -> Dict[str, Any]:
        """计算流式翻译的综合指标
        
        Args:
            translations: 翻译结果列表
            references: 参考翻译列表
            latencies: 延迟时间列表
            
        Returns:
            综合指标字典
        """
        # 计算BLEU分数
        bleu_score = self.calculate_bleu(translations, references)
        
        # 计算延迟指标
        latency_metrics = self.calculate_latency_metrics(latencies)
        
        # 计算综合得分
        total_score = self.calculate_total_score(
            bleu_score, 
            latency_metrics['avg_latency']
        )
        
        # 计算额外指标
        throughput = len(translations) / (sum(latencies) / 1000) if latencies else 0
        
        return {
            'bleu_score': bleu_score,
            'total_score': total_score,
            'throughput_sentences_per_second': throughput,
            **latency_metrics,
            'translation_count': len(translations),
            'lambda_weight': self.lambda_weight
        }
    
    def get_performance_trend(self, window_size: int = 10) -> Dict[str, Any]:
        """获取性能趋势分析
        
        Args:
            window_size: 滑动窗口大小
            
        Returns:
            趋势分析结果
        """
        if len(self.bleu_history) < window_size:
            return {'status': 'insufficient_data'}
        
        # 计算最近窗口的平均值
        recent_bleu = sum(self.bleu_history[-window_size:]) / window_size
        recent_latency = sum(self.latency_history[-window_size:]) / window_size if self.latency_history else 0
        recent_score = sum(self.score_history[-window_size:]) / window_size
        
        # 计算历史平均值
        historical_bleu = sum(self.bleu_history[:-window_size]) / (len(self.bleu_history) - window_size)
        historical_latency = sum(self.latency_history[:-window_size]) / (len(self.latency_history) - window_size) if len(self.latency_history) > window_size else 0
        historical_score = sum(self.score_history[:-window_size]) / (len(self.score_history) - window_size)
        
        # 计算趋势
        bleu_trend = (recent_bleu - historical_bleu) / historical_bleu if historical_bleu > 0 else 0
        latency_trend = (recent_latency - historical_latency) / historical_latency if historical_latency > 0 else 0
        score_trend = (recent_score - historical_score) / historical_score if historical_score > 0 else 0
        
        return {
            'status': 'success',
            'window_size': window_size,
            'recent_performance': {
                'bleu': recent_bleu,
                'latency': recent_latency,
                'score': recent_score
            },
            'historical_performance': {
                'bleu': historical_bleu,
                'latency': historical_latency,
                'score': historical_score
            },
            'trends': {
                'bleu_trend_percent': bleu_trend * 100,
                'latency_trend_percent': latency_trend * 100,
                'score_trend_percent': score_trend * 100
            }
        }
    
    def reset_history(self):
        """重置性能历史记录"""
        self.bleu_history.clear()
        self.latency_history.clear()
        self.score_history.clear()
        self.logger.info("Performance history reset")
    
    def export_metrics(self) -> Dict[str, Any]:
        """导出所有指标数据
        
        Returns:
            完整的指标数据
        """
        return {
            'bleu_history': self.bleu_history.copy(),
            'latency_history': self.latency_history.copy(),
            'score_history': self.score_history.copy(),
            'lambda_weight': self.lambda_weight,
            'total_evaluations': len(self.bleu_history)
        }