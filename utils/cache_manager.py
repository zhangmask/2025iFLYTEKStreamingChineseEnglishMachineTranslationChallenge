# -*- coding: utf-8 -*-
"""
翻译缓存管理器

实现LRU缓存策略，提高重复文本翻译的效率
"""

from typing import Optional, Dict, Any
from collections import OrderedDict
import hashlib
import time
import logging

class TranslationCache:
    """翻译缓存管理器
    
    使用LRU(Least Recently Used)策略管理翻译缓存，
    支持前缀匹配和相似度检测。
    """
    
    def __init__(self, max_size: int = 10000, enable_prefix_cache: bool = True):
        """
        初始化缓存管理器
        
        Args:
            max_size: 最大缓存条目数
            enable_prefix_cache: 是否启用前缀缓存
        """
        self.max_size = max_size
        self.enable_prefix_cache = enable_prefix_cache
        self.cache = OrderedDict()
        self.prefix_cache = OrderedDict()  # 前缀缓存
        
        # 统计信息
        self.hit_count = 0
        self.miss_count = 0
        self.prefix_hit_count = 0
        self.start_time = time.time()
        
        self.logger = logging.getLogger(__name__)
    
    def _generate_key(self, text: str) -> str:
        """生成缓存键
        
        Args:
            text: 输入文本
            
        Returns:
            MD5哈希值作为缓存键
        """
        return hashlib.md5(text.encode('utf-8')).hexdigest()
    
    def _generate_prefix_key(self, text: str, length: int = 10) -> str:
        """生成前缀缓存键
        
        Args:
            text: 输入文本
            length: 前缀长度
            
        Returns:
            前缀的MD5哈希值
        """
        prefix = text[:length] if len(text) > length else text
        return hashlib.md5(prefix.encode('utf-8')).hexdigest()
    
    def get(self, text: str) -> Optional[str]:
        """获取缓存的翻译
        
        Args:
            text: 源文本
            
        Returns:
            缓存的翻译结果，如果不存在返回None
        """
        key = self._generate_key(text)
        
        # 精确匹配
        if key in self.cache:
            # 移动到末尾（LRU策略）
            value = self.cache.pop(key)
            self.cache[key] = value
            self.hit_count += 1
            self.logger.debug(f"Cache hit for text: {text[:50]}...")
            return value
        
        # 前缀匹配（如果启用）
        if self.enable_prefix_cache:
            prefix_result = self._get_prefix_match(text)
            if prefix_result:
                self.prefix_hit_count += 1
                self.logger.debug(f"Prefix cache hit for text: {text[:50]}...")
                return prefix_result
        
        self.miss_count += 1
        self.logger.debug(f"Cache miss for text: {text[:50]}...")
        return None
    
    def _get_prefix_match(self, text: str) -> Optional[str]:
        """获取前缀匹配的翻译
        
        Args:
            text: 源文本
            
        Returns:
            前缀匹配的翻译结果
        """
        for length in [20, 15, 10, 5]:  # 尝试不同长度的前缀
            if len(text) < length:
                continue
                
            prefix_key = self._generate_prefix_key(text, length)
            if prefix_key in self.prefix_cache:
                cached_data = self.prefix_cache[prefix_key]
                # 检查相似度
                if self._calculate_similarity(text, cached_data['source']) > 0.8:
                    return cached_data['translation']
        
        return None
    
    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """计算文本相似度
        
        Args:
            text1: 文本1
            text2: 文本2
            
        Returns:
            相似度分数 (0-1)
        """
        # 简单的字符级相似度计算
        if not text1 or not text2:
            return 0.0
            
        longer = text1 if len(text1) > len(text2) else text2
        shorter = text2 if len(text1) > len(text2) else text1
        
        if len(longer) == 0:
            return 1.0
            
        # 计算编辑距离
        edit_distance = self._levenshtein_distance(longer, shorter)
        similarity = (len(longer) - edit_distance) / len(longer)
        
        return max(0.0, similarity)
    
    def _levenshtein_distance(self, s1: str, s2: str) -> int:
        """计算编辑距离"""
        if len(s1) < len(s2):
            return self._levenshtein_distance(s2, s1)
        
        if len(s2) == 0:
            return len(s1)
        
        previous_row = list(range(len(s2) + 1))
        for i, c1 in enumerate(s1):
            current_row = [i + 1]
            for j, c2 in enumerate(s2):
                insertions = previous_row[j + 1] + 1
                deletions = current_row[j] + 1
                substitutions = previous_row[j] + (c1 != c2)
                current_row.append(min(insertions, deletions, substitutions))
            previous_row = current_row
        
        return previous_row[-1]
    
    def put(self, text: str, translation: str):
        """存储翻译到缓存
        
        Args:
            text: 源文本
            translation: 翻译结果
        """
        key = self._generate_key(text)
        
        # 更新主缓存
        if key in self.cache:
            self.cache.pop(key)
        elif len(self.cache) >= self.max_size:
            # 删除最旧的条目
            self.cache.popitem(last=False)
        
        self.cache[key] = translation
        
        # 更新前缀缓存
        if self.enable_prefix_cache and len(text) >= 5:
            prefix_key = self._generate_prefix_key(text, 10)
            self.prefix_cache[prefix_key] = {
                'source': text,
                'translation': translation,
                'timestamp': time.time()
            }
            
            # 限制前缀缓存大小
            if len(self.prefix_cache) > self.max_size // 2:
                self.prefix_cache.popitem(last=False)
        
        self.logger.debug(f"Cached translation for text: {text[:50]}...")
    
    def clear(self):
        """清空缓存"""
        self.cache.clear()
        self.prefix_cache.clear()
        self.hit_count = 0
        self.miss_count = 0
        self.prefix_hit_count = 0
        self.start_time = time.time()
        self.logger.info("Cache cleared")
    
    def get_stats(self) -> Dict[str, Any]:
        """获取缓存统计信息
        
        Returns:
            包含缓存统计信息的字典
        """
        total_requests = self.hit_count + self.miss_count
        hit_rate = self.hit_count / total_requests if total_requests > 0 else 0
        prefix_hit_rate = self.prefix_hit_count / total_requests if total_requests > 0 else 0
        
        uptime = time.time() - self.start_time
        
        return {
            'hit_count': self.hit_count,
            'miss_count': self.miss_count,
            'prefix_hit_count': self.prefix_hit_count,
            'total_requests': total_requests,
            'hit_rate': hit_rate,
            'prefix_hit_rate': prefix_hit_rate,
            'cache_size': len(self.cache),
            'prefix_cache_size': len(self.prefix_cache),
            'max_size': self.max_size,
            'uptime_seconds': uptime,
            'requests_per_second': total_requests / uptime if uptime > 0 else 0
        }
    
    def get_memory_usage(self) -> Dict[str, int]:
        """获取内存使用情况
        
        Returns:
            内存使用统计
        """
        import sys
        
        cache_size = sys.getsizeof(self.cache)
        prefix_cache_size = sys.getsizeof(self.prefix_cache)
        
        # 估算缓存内容大小
        for key, value in self.cache.items():
            cache_size += sys.getsizeof(key) + sys.getsizeof(value)
        
        for key, value in self.prefix_cache.items():
            prefix_cache_size += sys.getsizeof(key) + sys.getsizeof(value)
        
        return {
            'main_cache_bytes': cache_size,
            'prefix_cache_bytes': prefix_cache_size,
            'total_bytes': cache_size + prefix_cache_size,
            'total_mb': (cache_size + prefix_cache_size) / (1024 * 1024)
        }