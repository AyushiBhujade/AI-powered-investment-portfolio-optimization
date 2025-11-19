"""
Kafka utility functions for producer and consumer operations
"""

from kafka import KafkaProducer, KafkaConsumer
import json
import logging

def create_producer(bootstrap_servers="localhost:9092"):
    """Create and return a Kafka producer"""
    try:
        producer = KafkaProducer(
            bootstrap_servers=bootstrap_servers,
            value_serializer=lambda x: json.dumps(x).encode('utf-8')
        )
        return producer
    except Exception as e:
        logging.error(f"Failed to create Kafka producer: {e}")
        return None

def create_consumer(topic, bootstrap_servers="localhost:9092", group_id="portfolio_group"):
    """Create and return a Kafka consumer"""
    try:
        consumer = KafkaConsumer(
            topic,
            bootstrap_servers=bootstrap_servers,
            group_id=group_id,
            value_deserializer=lambda x: json.loads(x.decode('utf-8'))
        )
        return consumer
    except Exception as e:
        logging.error(f"Failed to create Kafka consumer: {e}")
        return None

def publish_message(producer, topic, message):
    """Publish a message to a Kafka topic"""
    try:
        producer.send(topic, message)
        producer.flush()
        return True
    except Exception as e:
        logging.error(f"Failed to publish message: {e}")
        return False